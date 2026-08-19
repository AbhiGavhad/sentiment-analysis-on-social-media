"""Pydantic schemas for model info endpoints."""

from datetime import datetime

from pydantic import BaseModel


class ModelInfoResponse(BaseModel):
    model_name: str
    algorithm: str
    vectorizer: str
    accuracy: float
    feature_count: int | None
    trained_at: datetime | None
    dataset_name: str | None
    preprocessing_steps: list[str]
    vader_enabled: bool
    bert_enabled: bool = False
    bert_model: str | None = None
