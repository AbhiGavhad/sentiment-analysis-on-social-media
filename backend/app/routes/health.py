"""Health check route."""

from fastapi import APIRouter

from app.config import get_settings
from app.ml.bert_analyzer import BertSentimentAnalyzer
from app.ml.model_registry import ModelRegistry
from app.ml.predictor import SentimentPredictor

router = APIRouter()
settings = get_settings()


@router.get("")
def health():
    """GET /health — Service health and model status."""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "models": ModelRegistry.available_models(),
        "primary_model": "ensemble",
        "ensemble_components": {
            "bert": {
                "enabled": settings.bert_enabled,
                "available": BertSentimentAnalyzer.is_available(),
                "model": settings.bert_model_name,
            },
            "vader": {"enabled": settings.vader_enabled},
            "sklearn_lr": {"available": SentimentPredictor.is_available()},
        },
    }
