"""ML model metadata service."""

from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.connection import SessionLocal
from app.database.models import ModelMetadata
from app.ml.bert_analyzer import BertSentimentAnalyzer
from app.ml.predictor import SentimentPredictor
from app.schemas.model_info import ModelInfoResponse

settings = get_settings()

PREPROCESSING_STEPS = [
    "lowercase",
    "remove_urls",
    "remove_html",
    "remove_emojis",
    "remove_punctuation",
    "remove_numbers",
    "tokenization",
    "stopword_removal",
    "lemmatization",
    "whitespace_cleanup",
]


class ModelInfoService:
    """Service layer for model metadata."""

    @staticmethod
    def get_model_info(db: Session | None = None) -> ModelInfoResponse:
        """Return ML model configuration and metadata."""
        close_session = False
        if db is None:
            db = SessionLocal()
            close_session = True

        try:
            metadata = (
                db.query(ModelMetadata)
                .order_by(ModelMetadata.trained_at.desc())
                .first()
            )
        finally:
            if close_session:
                db.close()

        feature_count = metadata.feature_count if metadata else 5000
        sklearn_accuracy = metadata.accuracy if metadata else 0.0

        return ModelInfoResponse(
            model_name="ensemble_bert_vader_lr",
            algorithm="Ensemble (BERT 45% + VADER 30% + Logistic Regression 25%)",
            vectorizer="TF-IDF + BERT Tokenizer",
            accuracy=sklearn_accuracy,
            feature_count=feature_count,
            trained_at=metadata.trained_at if metadata else None,
            dataset_name=metadata.dataset_name if metadata else "Social Media Sentiment Dataset",
            preprocessing_steps=PREPROCESSING_STEPS,
            vader_enabled=settings.vader_enabled,
            bert_enabled=settings.bert_enabled and BertSentimentAnalyzer.is_available(),
            bert_model=settings.bert_model_name if settings.bert_enabled else None,
        )
