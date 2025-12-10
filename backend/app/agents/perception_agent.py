"""
AURORA Perception Agent (Phase 2 - ML Enhanced)
Understands commands using ML, observes events, classifies intents
"""
import re
from typing import Dict, Any, Optional, List
from pathlib import Path
from app.agents.base_agent import BaseAgent
from app.db.models import AgentType
from loguru import logger


class PerceptionAgent(BaseAgent):
    """
    Perception Agent - First layer of AURORA intelligence (ML-Enhanced)
    Responsibilities:
    - ML-based intent classification
    - Advanced entity extraction with NER
    - Slot extraction and validation
    - Event observation
    """
    
    def __init__(self):
        super().__init__(AgentType.PERCEPTION, "Perception Agent")
        
        # Initialize ML components
        self.use_ml = True
        self.ml_classifier = None
        self.entity_extractor = None
        
        try:
            # Try to load trained model
            from app.ml.intent_classifier import IntentClassifier
            
            models_dir = Path(__file__).parent.parent / "ml" / "models"
            latest_model = self._get_latest_model(models_dir)
            
            if latest_model:
                self.ml_classifier = IntentClassifier(model_path=str(latest_model))
                logger.info(f"Loaded ML classifier from {latest_model}")
            else:
                logger.warning("No trained model found, using rule-based fallback")
                self.use_ml = False
        except Exception as e:
            logger.warning(f"Failed to load ML classifier: {e}, using rule-based fallback")
            self.use_ml = False
        
        # Initialize entity extractor
        try:
            from app.ml.entity_extractor import EntityExtractor
            self.entity_extractor = EntityExtractor()
            logger.info("Entity extractor initialized")
        except Exception as e:
            logger.error(f"Failed to initialize entity extractor: {e}")
            self.entity_extractor = None
        
        # Fallback: Simple rule-based intent patterns
        self.intent_patterns = {
            "organize_files": [
                r"organize|sort|arrange|clean up",
                r"files?|folders?|downloads?|desktop|documents"
            ],
            "find_files": [
                r"find|search|locate|look for",
                r"files?|documents?|images?|videos?"
            ],
            "delete_files": [
                r"delete|remove|trash|clean",
                r"files?|duplicates?|old|unused"
            ],
            "backup_files": [
                r"backup|save|copy|archive",
                r"files?|folders?|data"
            ],
            "open_app": [
                r"open|launch|start|run",
                r"app|application|program|software"
            ],
            "system_info": [
                r"show|display|get|check",
                r"system|cpu|memory|disk|status|info"
            ],
            "schedule_task": [
                r"schedule|remind|set|create",
                r"task|reminder|alarm|timer"
            ]
        }
    
    def _get_latest_model(self, models_dir: Path) -> Optional[Path]:
        """Get the latest trained model"""
        if not models_dir.exists():
            return None
        
        models = list(models_dir.glob("intent_classifier_v*"))
        if not models:
            return None
        
        # Sort by version number
        models.sort(key=lambda p: int(p.name.split("_v")[1]) if "_v" in p.name else 0)
        return models[-1] if models else None
    
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process user command and extract intent + slots (ML-Enhanced)
        
        Args:
            input_data: {"command": "user command text"}
            task_id: Optional task ID
            
        Returns:
            {
                "intent": "intent_name",
                "confidence": 0.0-1.0,
                "slots": {...},
                "original_command": "...",
                "method": "ml" or "rule_based"
            }
        """
        command = input_data.get("command", "").strip()
        
        if not command:
            return {
                "intent": "unknown",
                "confidence": 0.0,
                "slots": {},
                "original_command": command,
                "method": "none",
                "error": "Empty command"
            }
        
        # Classify intent using ML or fallback
        if self.use_ml and self.ml_classifier:
            intent, confidence = self.ml_classifier.predict(command)
            method = "ml"
            logger.info(f"ML Classification: {intent} (confidence: {confidence:.2f})")
        else:
            intent, confidence = self._classify_intent_rule_based(command.lower())
            method = "rule_based"
            logger.info(f"Rule-based Classification: {intent} (confidence: {confidence:.2f})")
        
        # Extract slots using advanced entity extraction
        if self.entity_extractor:
            entities = self.entity_extractor.extract(command)
            slots = self._entities_to_slots(entities, intent)
        else:
            slots = self._extract_slots_basic(command.lower(), intent)
        
        logger.info(f"Extracted slots: {slots}")
        
        return {
            "intent": intent,
            "confidence": confidence,
            "slots": slots,
            "original_command": command,
            "method": method
        }
    
    def _classify_intent_rule_based(self, command: str) -> tuple[str, float]:
        """
        Fallback: Rule-based intent classification
        
        Returns:
            (intent_name, confidence_score)
        """
        best_intent = "unknown"
        best_score = 0.0
        
        for intent, patterns in self.intent_patterns.items():
            score = 0.0
            matches = 0
            
            for pattern in patterns:
                if re.search(pattern, command, re.IGNORECASE):
                    matches += 1
            
            if matches > 0:
                score = matches / len(patterns)
                
                if score > best_score:
                    best_score = score
                    best_intent = intent
        
        confidence = min(best_score * 1.2, 1.0) if best_score > 0 else 0.0
        
        return best_intent, confidence
    
    def _entities_to_slots(self, entities: Dict[str, List], intent: str) -> Dict[str, Any]:
        """
        Convert extracted entities to intent-specific slots
        
        Args:
            entities: Extracted entities from EntityExtractor
            intent: Classified intent
            
        Returns:
            Dictionary of slots
        """
        slots = {}
        
        # Add all extracted entities
        for key, value in entities.items():
            if value:  # Only add non-empty
                if len(value) == 1:
                    slots[key] = value[0]
                else:
                    slots[key] = value
        
        # Intent-specific slot mapping
        if intent == "organize_files":
            slots["action"] = "organize"
            if "criteria" not in slots and entities.get("criteria"):
                slots["criteria"] = entities["criteria"][0]
            else:
                slots["criteria"] = "by_type"  # default
        
        elif intent == "find_files":
            slots["action"] = "search"
        
        elif intent == "delete_files":
            slots["action"] = "delete"
            slots["confirmation_required"] = True
        
        elif intent == "backup_files":
            slots["action"] = "backup"
        
        elif intent == "open_app":
            slots["action"] = "launch"
        
        elif intent == "system_info":
            slots["action"] = "query"
            if entities.get("info_type"):
                slots["info_type"] = entities["info_type"][0] if isinstance(entities["info_type"], list) else entities["info_type"]
            else:
                slots["info_type"] = "all"
        
        elif intent == "schedule_task":
            slots["action"] = "schedule"
        
        return slots
    
    def _extract_slots_basic(self, command: str, intent: str) -> Dict[str, Any]:
        """
        Basic slot extraction (fallback if entity extractor fails)
        """
        slots = {}
        
        # File types
        file_types = []
        for ft in ["pdf", "image", "photo", "video", "document", "doc"]:
            if ft in command:
                file_types.append(ft)
        if file_types:
            slots["file_types"] = file_types
        
        # Locations
        locations = []
        for loc in ["desktop", "downloads", "documents", "pictures", "videos"]:
            if loc in command:
                locations.append(loc)
        if locations:
            slots["locations"] = locations
        
        # Intent-specific action
        if intent == "organize_files":
            slots["action"] = "organize"
            slots["criteria"] = "by_type"
        elif intent == "find_files":
            slots["action"] = "search"
        elif intent == "delete_files":
            slots["action"] = "delete"
            slots["confirmation_required"] = True
        elif intent == "backup_files":
            slots["action"] = "backup"
        elif intent == "open_app":
            slots["action"] = "launch"
        elif intent == "system_info":
            slots["action"] = "query"
            slots["info_type"] = "all"
        
        return slots


# Global instance
perception_agent = PerceptionAgent()
