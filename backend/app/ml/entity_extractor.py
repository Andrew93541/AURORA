"""
Entity Extractor using spaCy NER
Advanced entity extraction for slot filling
"""
import spacy
from spacy.matcher import Matcher
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import re
from loguru import logger


class EntityExtractor:
    """
    Custom entity extraction for AURORA commands
    Uses spaCy NER + custom patterns
    """
    
    def __init__(self):
        """Initialize entity extractor"""
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("Downloading spaCy model en_core_web_sm...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        # Initialize matcher for custom patterns
        self.matcher = Matcher(self.nlp.vocab)
        self._add_patterns()
        
        logger.info("Entity extractor initialized")
    
    def _add_patterns(self):
        """Add custom entity patterns"""
        # File type patterns
        file_type_pattern = [
            {"LOWER": {"IN": ["pdf", "pdfs", "image", "images", "photo", "photos",
                              "video", "videos", "document", "documents", "doc", "docs",
                              "file", "files", "folder", "folders"]}}
        ]
        self.matcher.add("FILE_TYPE", [file_type_pattern])
        
        # Location patterns
        location_pattern = [
            {"LOWER": {"IN": ["desktop", "downloads", "documents", "pictures",
                              "videos", "music", "folder"]}}
        ]
        self.matcher.add("LOCATION", [location_pattern])
        
        # Time reference patterns
        time_patterns = [
            [{"LOWER": "last"}, {"LOWER": {"IN": ["week", "month", "year"]}}],
            [{"LOWER": "this"}, {"LOWER": {"IN": ["week", "month", "year"]}}],
            [{"LOWER": {"IN": ["today", "yesterday", "tomorrow"]}}],
            [{"LOWER": "older"}, {"LOWER": "than"}, {"IS_DIGIT": True}, {"LOWER": {"IN": ["days", "weeks", "months", "years"]}}],
        ]
        for pattern in time_patterns:
            self.matcher.add("TIME_REF", [pattern])
        
        # App name patterns
        app_patterns = [
            [{"LOWER": "visual"}, {"LOWER": "studio"}, {"LOWER": "code"}],
            [{"LOWER": {"IN": ["chrome", "firefox", "edge", "safari", "browser"]}}],
            [{"LOWER": {"IN": ["notepad", "word", "excel", "powerpoint"]}}],
            [{"LOWER": {"IN": ["spotify", "discord", "slack", "teams"]}}],
        ]
        for pattern in app_patterns:
            self.matcher.add("APP_NAME", [pattern])
    
    def extract(self, text: str) -> Dict[str, Any]:
        """
        Extract all entities from text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of extracted entities
        """
        doc = self.nlp(text.lower())
        
        entities = {
            "file_types": [],
            "locations": [],
            "time_references": [],
            "app_names": [],
            "sizes": [],
            "search_terms": [],
            "criteria": [],
            "destinations": []
        }
        
        # Extract using matcher
        matches = self.matcher(doc)
        for match_id, start, end in matches:
            span = doc[start:end]
            label = self.nlp.vocab.strings[match_id]
            
            if label == "FILE_TYPE":
                entities["file_types"].append(span.text)
            elif label == "LOCATION":
                entities["locations"].append(span.text)
            elif label == "TIME_REF":
                entities["time_references"].append(span.text)
            elif label == "APP_NAME":
                entities["app_names"].append(span.text)
        
        # Extract sizes (e.g., "100MB", "2GB")
        size_pattern = r"(\d+)\s*(mb|gb|kb|bytes?)"
        sizes = re.findall(size_pattern, text.lower())
        if sizes:
            entities["sizes"] = [f"{num}{unit}" for num, unit in sizes]
        
        # Extract quoted search terms
        quoted = re.findall(r'"([^"]+)"', text)
        if quoted:
            entities["search_terms"].extend(quoted)
        
        # Extract "named X" or "called X"
        named = re.search(r"(?:named|called)\s+(\w+)", text.lower())
        if named:
            entities["search_terms"].append(named.group(1))
        
        # Extract organization criteria
        if re.search(r"by\s+(type|date|size|name)", text.lower()):
            criteria = re.search(r"by\s+(type|date|size|name)", text.lower()).group(1)
            entities["criteria"].append(criteria)
        
        # Extract destinations (e.g., "to external drive")
        dest = re.search(r"to\s+([a-z]:\\[^\s]+|/[^\s]+|[\w\s]+(?:drive|folder))", text.lower())
        if dest:
            entities["destinations"].append(dest.group(1))
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def extract_with_confidence(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract entities with confidence scores
        
        Args:
            text: Input text
            
        Returns:
            List of entity dictionaries with confidence
        """
        doc = self.nlp(text.lower())
        entities = []
        
        # Use spaCy's NER for confidence
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char,
                "confidence": 0.9  # spaCy doesn't provide confidence, use default
            })
        
        # Add matcher results
        matches = self.matcher(doc)
        for match_id, start, end in matches:
            span = doc[start:end]
            label = self.nlp.vocab.strings[match_id]
            
            entities.append({
                "text": span.text,
                "label": label,
                "start": span.start_char,
                "end": span.end_char,
                "confidence": 0.95  # Pattern matches have high confidence
            })
        
        return entities
    
    def parse_time_reference(self, time_ref: str) -> Optional[datetime]:
        """
        Parse time reference to datetime
        
        Args:
            time_ref: Time reference string (e.g., "last week", "3 days ago")
            
        Returns:
            datetime object or None
        """
        now = datetime.now()
        
        if "today" in time_ref:
            return now
        elif "yesterday" in time_ref:
            return now - timedelta(days=1)
        elif "tomorrow" in time_ref:
            return now + timedelta(days=1)
        elif "last week" in time_ref:
            return now - timedelta(weeks=1)
        elif "last month" in time_ref:
            return now - timedelta(days=30)
        elif "last year" in time_ref:
            return now - timedelta(days=365)
        
        # Parse "X days/weeks/months ago"
        match = re.search(r"(\d+)\s*(days?|weeks?|months?|years?)", time_ref)
        if match:
            num = int(match.group(1))
            unit = match.group(2)
            
            if "day" in unit:
                return now - timedelta(days=num)
            elif "week" in unit:
                return now - timedelta(weeks=num)
            elif "month" in unit:
                return now - timedelta(days=num * 30)
            elif "year" in unit:
                return now - timedelta(days=num * 365)
        
        return None
