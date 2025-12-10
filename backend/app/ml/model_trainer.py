"""
Model Trainer
Automated training pipeline for AURORA ML models
"""
import json
from pathlib import Path
from typing import List, Tuple, Dict
import random
from loguru import logger

from app.ml.intent_classifier import IntentClassifier, load_training_data
from app.db.database import db
from app.db.models import ModelMeta


class ModelTrainer:
    """
    Automated model training pipeline
    """
    
    def __init__(self):
        self.data_dir = Path(__file__).parent / "data"
        self.models_dir = Path(__file__).parent / "models"
        self.models_dir.mkdir(parents=True, exist_ok=True)
    
    async def train_intent_classifier(
        self,
        n_iter: int = 30,
        test_split: float = 0.2
    ) -> Dict[str, any]:
        """
        Train intent classification model
        
        Args:
            n_iter: Number of training iterations
            test_split: Fraction of data for testing
            
        Returns:
            Training results and metrics
        """
        logger.info("Starting intent classifier training...")
        
        # Load training data
        training_file = self.data_dir / "training_examples.json"
        if not training_file.exists():
            raise FileNotFoundError(f"Training data not found: {training_file}")
        
        all_data = load_training_data(str(training_file))
        logger.info(f"Loaded {len(all_data)} training examples")
        
        # Split into train/test
        random.shuffle(all_data)
        split_idx = int(len(all_data) * (1 - test_split))
        train_data = all_data[:split_idx]
        test_data = all_data[split_idx:]
        
        logger.info(f"Train: {len(train_data)}, Test: {len(test_data)}")
        
        # Create and train classifier
        classifier = IntentClassifier()
        classifier.train(train_data, n_iter=n_iter)
        
        # Evaluate
        metrics = classifier.evaluate(test_data)
        
        # Save model
        model_version = f"intent_classifier_v{self._get_next_version()}"
        model_path = self.models_dir / model_version
        classifier.save(str(model_path))
        
        # Save metadata to database
        await self._save_model_metadata(
            model_name="intent_classifier",
            model_type="text_classification",
            version=model_version,
            file_path=str(model_path),
            metrics=metrics,
            training_data_size=len(train_data)
        )
        
        logger.success(f"Model trained and saved: {model_path}")
        logger.info(f"Accuracy: {metrics['accuracy']:.2%}")
        
        return {
            "model_path": str(model_path),
            "metrics": metrics,
            "train_size": len(train_data),
            "test_size": len(test_data)
        }
    
    def _get_next_version(self) -> int:
        """Get next model version number"""
        existing_models = list(self.models_dir.glob("intent_classifier_v*"))
        if not existing_models:
            return 1
        
        versions = []
        for model_path in existing_models:
            try:
                version = int(model_path.name.split("_v")[1])
                versions.append(version)
            except (IndexError, ValueError):
                continue
        
        return max(versions) + 1 if versions else 1
    
    async def _save_model_metadata(
        self,
        model_name: str,
        model_type: str,
        version: str,
        file_path: str,
        metrics: Dict[str, float],
        training_data_size: int
    ):
        """Save model metadata to database"""
        try:
            # Deactivate previous versions
            await db.models_meta.update_many(
                {"model_name": model_name},
                {"$set": {"is_active": False}}
            )
            
            # Save new model metadata
            model_meta = ModelMeta(
                model_name=model_name,
                model_type=model_type,
                version=version,
                file_path=file_path,
                metrics=metrics,
                training_data_size=training_data_size,
                is_active=True
            )
            
            await db.models_meta.insert_one(
                model_meta.model_dump(by_alias=True, exclude={"id"})
            )
            
            logger.info(f"Model metadata saved to database")
            
        except Exception as e:
            logger.error(f"Error saving model metadata: {e}")
    
    async def get_active_model(self, model_name: str) -> Dict[str, any]:
        """Get active model metadata"""
        model_doc = await db.models_meta.find_one({
            "model_name": model_name,
            "is_active": True
        })
        
        if model_doc:
            return {
                "version": model_doc["version"],
                "file_path": model_doc["file_path"],
                "metrics": model_doc["metrics"],
                "created_at": model_doc["created_at"]
            }
        
        return None


# CLI for training
if __name__ == "__main__":
    import asyncio
    from app.db.database import db
    
    async def main():
        # Connect to database
        await db.connect()
        
        # Train model
        trainer = ModelTrainer()
        results = await trainer.train_intent_classifier(n_iter=30)
        
        print("\n" + "="*50)
        print("TRAINING COMPLETE")
        print("="*50)
        print(f"Model Path: {results['model_path']}")
        print(f"Accuracy: {results['metrics']['accuracy']:.2%}")
        print(f"Training Examples: {results['train_size']}")
        print(f"Test Examples: {results['test_size']}")
        print("\nPer-Intent Accuracy:")
        for intent, acc in results['metrics']['per_intent_accuracy'].items():
            print(f"  {intent}: {acc:.2%}")
        
        # Disconnect
        await db.disconnect()
    
    asyncio.run(main())
