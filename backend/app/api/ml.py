"""
ML Management API Routes
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any
from pathlib import Path

from app.ml.model_trainer import ModelTrainer
from app.db.database import db
from loguru import logger


router = APIRouter(prefix="/ml", tags=["ml"])


class TrainRequest(BaseModel):
    n_iter: int = 30
    test_split: float = 0.2


class ModelInfo(BaseModel):
    model_name: str
    version: str
    metrics: Dict[str, float]
    created_at: str
    is_active: bool


@router.post("/train")
async def train_model(request: TrainRequest):
    """
    Train intent classification model
    """
    try:
        trainer = ModelTrainer()
        results = await trainer.train_intent_classifier(
            n_iter=request.n_iter,
            test_split=request.test_split
        )
        
        return {
            "success": True,
            "message": "Model trained successfully",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error training model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/models", response_model=List[ModelInfo])
async def list_models():
    """Get list of all models"""
    try:
        cursor = db.models_meta.find().sort("created_at", -1)
        models = []
        
        async for model_doc in cursor:
            models.append(ModelInfo(
                model_name=model_doc["model_name"],
                version=model_doc["version"],
                metrics=model_doc["metrics"],
                created_at=model_doc["created_at"].isoformat(),
                is_active=model_doc["is_active"]
            ))
        
        return models
        
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/models/active")
async def get_active_model():
    """Get currently active model"""
    try:
        trainer = ModelTrainer()
        model_info = await trainer.get_active_model("intent_classifier")
        
        if not model_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active model found"
            )
        
        return model_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting active model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/evaluate")
async def evaluate_model():
    """Evaluate current model performance"""
    try:
        from app.ml.intent_classifier import load_training_data
        from app.ml.model_trainer import ModelTrainer
        
        trainer = ModelTrainer()
        model_info = await trainer.get_active_model("intent_classifier")
        
        if not model_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active model found"
            )
        
        # Load test data
        data_file = Path(__file__).parent.parent / "ml" / "data" / "training_examples.json"
        test_data = load_training_data(str(data_file))
        
        # Load and evaluate model
        from app.ml.intent_classifier import IntentClassifier
        classifier = IntentClassifier(model_path=model_info["file_path"])
        metrics = classifier.evaluate(test_data)
        
        return {
            "model_version": model_info["version"],
            "metrics": metrics
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
