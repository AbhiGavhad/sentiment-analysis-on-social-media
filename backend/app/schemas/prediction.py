"""Pydantic schemas for prediction endpoints."""

from datetime import datetime

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000, description="Text to analyze")
    source: str = Field(default="custom_text", pattern="^(reddit|twitter|custom_text)$")


class PredictionResponse(BaseModel):
    id: int
    source: str
    input_text: str
    prediction: str
    confidence: float
    vader_compound: float | None = None
    emoji: str
    processing_time_ms: float
    created_at: datetime

    model_config = {"from_attributes": True}


class RedditRequest(BaseModel):
    rss_url: str = Field(..., min_length=10, description="Reddit RSS feed URL")
    limit: int = Field(default=10, ge=1, le=50, description="Max posts to analyze")


class RedditResponse(BaseModel):
    rss_url: str
    posts_analyzed: int
    results: list[PredictionResponse]
