"""Prediction business logic — orchestrates ML pipeline and persistence."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import Prediction
from app.ml.pipeline import run_sentiment_pipeline
from app.schemas.prediction import PredictionResponse
from app.utils.sentiment_utils import get_sentiment_emoji
from app.utils.timing import timer


class PredictionService:
    """Service layer for sentiment prediction."""

    @staticmethod
    def _to_response(record: Prediction) -> PredictionResponse:
        return PredictionResponse(
            id=record.id,
            source=record.source,
            input_text=record.input_text,
            prediction=record.prediction,
            confidence=record.confidence,
            vader_compound=record.vader_compound,
            emoji=get_sentiment_emoji(record.prediction),
            processing_time_ms=record.processing_time_ms,
            created_at=record.created_at,
        )

    @staticmethod
    def analyze_text(db: Session, text: str, source: str = "custom_text") -> PredictionResponse:
        """
        Run full ML pipeline on input text and persist result.

        Pipeline: preprocess → TF-IDF → Logistic Regression → VADER → save to DB.
        """
        with timer() as elapsed:
            prediction, confidence, vader_compound = run_sentiment_pipeline(text)

        record = Prediction(
            source=source,
            input_text=text.strip(),
            prediction=prediction,
            confidence=round(confidence, 4),
            vader_compound=round(vader_compound, 4) if vader_compound is not None else None,
            processing_time_ms=round(elapsed(), 2),
            created_at=datetime.utcnow(),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return PredictionService._to_response(record)
