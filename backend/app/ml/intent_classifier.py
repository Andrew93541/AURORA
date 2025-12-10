"""
Intent Classifier using spaCy
ML-based text classification for command intent recognition
"""
import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
import random
import json
from pathlib import Path
from typing import List, Dict, Tuple
from loguru import logger


class IntentClassifier:
    """
    ML-based intent classifier using spaCy's TextCategorizer
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize classifier
        
        Args:
            model_path: Path to saved model, or None to create new
        """
        if model_path and Path(model_path).exists():
            self.nlp = spacy.load(model_path)
            logger.info(f"Loaded model from {model_path}")
        else:
            # Create blank English model
            self.nlp = spacy.blank("en")
            
            # Add text categorizer to pipeline
            if "textcat" not in self.nlp.pipe_names:
                textcat = self.nlp.add_pipe("textcat", last=True)
                
                # Add intent labels
                intents = [
                    "organize_files",
                    "find_files",
                    "delete_files",
                    "backup_files",
                    "open_app",
                    "system_info",
                    "schedule_task"
                ]
                
                for intent in intents:
                    textcat.add_label(intent)
                
                logger.info("Created new model with text categorizer")
    
    def train(
        self,
        training_data: List[Tuple[str, Dict]],
        n_iter: int = 30,
        dropout: float = 0.2
    ):
        """
        Train the classifier
        
        Args:
            training_data: List of (text, {"cats": {"intent": score}})
            n_iter: Number of training iterations
            dropout: Dropout rate
        """
        logger.info(f"Training on {len(training_data)} examples for {n_iter} iterations")
        
        # Get the text categorizer
        textcat = self.nlp.get_pipe("textcat")
        
        # Disable other pipes during training
        other_pipes = [pipe for pipe in self.nlp.pipe_names if pipe != "textcat"]
        
        with self.nlp.disable_pipes(*other_pipes):
            optimizer = self.nlp.begin_training()
            
            for iteration in range(n_iter):
                random.shuffle(training_data)
                losses = {}
                
                # Batch the examples
                batches = minibatch(training_data, size=compounding(4.0, 32.0, 1.001))
                
                for batch in batches:
                    examples = []
                    for text, annotations in batch:
                        doc = self.nlp.make_doc(text)
                        example = Example.from_dict(doc, annotations)
                        examples.append(example)
                    
                    self.nlp.update(examples, drop=dropout, losses=losses, sgd=optimizer)
                
                if (iteration + 1) % 5 == 0:
                    logger.info(f"Iteration {iteration + 1}/{n_iter} - Loss: {losses.get('textcat', 0):.4f}")
        
        logger.success("Training completed")
    
    def predict(self, text: str) -> Tuple[str, float]:
        """
        Predict intent for text
        
        Args:
            text: Input text
            
        Returns:
            (intent, confidence) tuple
        """
        doc = self.nlp(text)
        
        # Get scores for all categories
        scores = doc.cats
        
        # Find highest scoring intent
        best_intent = max(scores, key=scores.get)
        confidence = scores[best_intent]
        
        return best_intent, confidence
    
    def predict_all(self, text: str) -> Dict[str, float]:
        """
        Get scores for all intents
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of intent -> confidence
        """
        doc = self.nlp(text)
        return doc.cats
    
    def save(self, output_dir: str):
        """Save model to disk"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        self.nlp.to_disk(output_path)
        logger.info(f"Model saved to {output_path}")
    
    def evaluate(self, test_data: List[Tuple[str, Dict]]) -> Dict[str, float]:
        """
        Evaluate model on test data
        
        Args:
            test_data: List of (text, {"cats": {"intent": score}})
            
        Returns:
            Evaluation metrics
        """
        correct = 0
        total = len(test_data)
        
        intent_stats = {}
        
        for text, annotations in test_data:
            predicted_intent, confidence = self.predict(text)
            
            # Get true intent (the one with score 1.0)
            true_intent = [k for k, v in annotations["cats"].items() if v == 1.0][0]
            
            if predicted_intent == true_intent:
                correct += 1
            
            # Track per-intent accuracy
            if true_intent not in intent_stats:
                intent_stats[true_intent] = {"correct": 0, "total": 0}
            
            intent_stats[true_intent]["total"] += 1
            if predicted_intent == true_intent:
                intent_stats[true_intent]["correct"] += 1
        
        accuracy = correct / total if total > 0 else 0.0
        
        # Calculate per-intent accuracy
        per_intent_accuracy = {}
        for intent, stats in intent_stats.items():
            per_intent_accuracy[intent] = stats["correct"] / stats["total"] if stats["total"] > 0 else 0.0
        
        logger.info(f"Overall Accuracy: {accuracy:.2%}")
        for intent, acc in per_intent_accuracy.items():
            logger.info(f"  {intent}: {acc:.2%}")
        
        return {
            "accuracy": accuracy,
            "per_intent_accuracy": per_intent_accuracy,
            "total_examples": total,
            "correct_predictions": correct
        }


def load_training_data(file_path: str) -> List[Tuple[str, Dict]]:
    """
    Load training data from JSON file
    
    Args:
        file_path: Path to training data JSON
        
    Returns:
        List of (text, annotations) tuples
    """
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    training_data = []
    
    for example in data:
        text = example["text"]
        intent = example["intent"]
        
        # Create categorical annotations
        # All intents get 0.0 except the true intent which gets 1.0
        cats = {
            "organize_files": 0.0,
            "find_files": 0.0,
            "delete_files": 0.0,
            "backup_files": 0.0,
            "open_app": 0.0,
            "system_info": 0.0,
            "schedule_task": 0.0
        }
        cats[intent] = 1.0
        
        training_data.append((text, {"cats": cats}))
    
    return training_data
