"""
AURORA Trainer Agent
Learns from past executions and improves the system
"""
from typing import Dict, Any, Optional, List
from app.agents.base_agent import BaseAgent
from app.db.models import AgentType
from app.db.database import db
from loguru import logger


class TrainerAgent(BaseAgent):
    """
    Trainer Agent - Learning and improvement layer
    Responsibilities:
    - Pattern recognition from past tasks
    - Policy adjustment
    - Model improvement suggestions
    - Behavioral pattern learning
    """
    
    def __init__(self):
        super().__init__(AgentType.TRAINER, "Trainer Agent")
        self.learning_rate = 0.1
        self.patterns = {}
    
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Learn from task execution
        
        Args:
            input_data: {
                "task_id": str,
                "intent": str,
                "reward": float,
                "success": bool,
                "metrics": {...}
            }
            task_id: Optional task ID
            
        Returns:
            {
                "patterns_updated": [...],
                "suggestions": [...],
                "learning_applied": bool
            }
        """
        intent = input_data.get("intent")
        reward = input_data.get("reward", 0.0)
        success = input_data.get("success", False)
        
        if not intent:
            return {
                "patterns_updated": [],
                "suggestions": [],
                "learning_applied": False,
                "error": "No intent provided"
            }
        
        # Update patterns
        patterns_updated = await self._update_patterns(intent, reward, success)
        
        # Generate improvement suggestions
        suggestions = await self._generate_suggestions(intent, input_data)
        
        # Log learning
        logger.info(f"Learning from intent '{intent}': reward={reward:.2f}, success={success}")
        
        return {
            "patterns_updated": patterns_updated,
            "suggestions": suggestions,
            "learning_applied": True
        }
    
    async def _update_patterns(
        self,
        intent: str,
        reward: float,
        success: bool
    ) -> List[str]:
        """Update learned patterns based on task outcome"""
        patterns_updated = []
        
        # Initialize pattern tracking for this intent if not exists
        if intent not in self.patterns:
            self.patterns[intent] = {
                "total_attempts": 0,
                "successful_attempts": 0,
                "average_reward": 0.0,
                "best_reward": 0.0,
                "common_failures": []
            }
        
        pattern = self.patterns[intent]
        
        # Update statistics
        pattern["total_attempts"] += 1
        if success:
            pattern["successful_attempts"] += 1
        
        # Update average reward (exponential moving average)
        old_avg = pattern["average_reward"]
        pattern["average_reward"] = (
            old_avg * (1 - self.learning_rate) + reward * self.learning_rate
        )
        
        # Update best reward
        if reward > pattern["best_reward"]:
            pattern["best_reward"] = reward
            patterns_updated.append(f"New best reward for '{intent}': {reward:.2f}")
        
        # Calculate success rate
        success_rate = pattern["successful_attempts"] / pattern["total_attempts"]
        
        patterns_updated.append(
            f"Updated '{intent}' pattern: {pattern['total_attempts']} attempts, "
            f"{success_rate:.1%} success rate"
        )
        
        # Store patterns to database for persistence
        await self._persist_patterns()
        
        return patterns_updated
    
    async def _generate_suggestions(
        self,
        intent: str,
        input_data: Dict[str, Any]
    ) -> List[str]:
        """Generate improvement suggestions based on patterns"""
        suggestions = []
        
        if intent not in self.patterns:
            return suggestions
        
        pattern = self.patterns[intent]
        success_rate = (
            pattern["successful_attempts"] / pattern["total_attempts"]
            if pattern["total_attempts"] > 0
            else 0.0
        )
        
        # Suggest improvements based on success rate
        if success_rate < 0.5 and pattern["total_attempts"] >= 3:
            suggestions.append(
                f"Low success rate ({success_rate:.1%}) for '{intent}'. "
                "Consider reviewing intent classification or execution logic."
            )
        
        # Suggest optimizations based on reward
        if pattern["average_reward"] < 0.6 and pattern["total_attempts"] >= 5:
            suggestions.append(
                f"Average reward ({pattern['average_reward']:.2f}) is below optimal. "
                "Consider optimizing execution steps or improving error handling."
            )
        
        # Suggest training data collection
        if pattern["total_attempts"] >= 10:
            suggestions.append(
                f"Collected {pattern['total_attempts']} examples for '{intent}'. "
                "Ready to train ML model for better intent classification."
            )
        
        return suggestions
    
    async def _persist_patterns(self):
        """Persist learned patterns to database"""
        try:
            # Store patterns as metrics in database
            for intent, pattern in self.patterns.items():
                await db.metrics.update_one(
                    {"metric_type": "learned_pattern", "name": intent},
                    {
                        "$set": {
                            "metric_type": "learned_pattern",
                            "name": intent,
                            "value": pattern["average_reward"],
                            "metadata": pattern
                        }
                    },
                    upsert=True
                )
        except Exception as e:
            logger.warning(f"Failed to persist patterns: {e}")
    
    async def load_patterns(self):
        """Load previously learned patterns from database"""
        try:
            cursor = db.metrics.find({"metric_type": "learned_pattern"})
            async for doc in cursor:
                intent = doc.get("name")
                metadata = doc.get("metadata", {})
                if intent and metadata:
                    self.patterns[intent] = metadata
            
            logger.info(f"Loaded {len(self.patterns)} learned patterns")
        except Exception as e:
            logger.warning(f"Failed to load patterns: {e}")


# Global instance
trainer_agent = TrainerAgent()
