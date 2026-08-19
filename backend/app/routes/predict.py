"""Prediction route."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.prediction import PredictRequest, PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("", response_model=PredictionResponse)
def predict_sentiment(request: PredictRequest, db: Session = Depends(get_db)):
    """
    POST /predict — Analyze custom text sentiment.

    Runs preprocessing, TF-IDF vectorization, ML prediction, and VADER analysis.
    """
    return PredictionService.analyze_text(db, text=request.text, source=request.source)
