"""Pydantic schemas for dashboard endpoints."""

from datetime import datetime

from pydantic import BaseModel


class RecentAnalysisItem(BaseModel):
    id: int
    source: str
    input_text: str
    prediction: str
    confidence: float
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardResponse(BaseModel):
    total_posts: int
    positive_count: int
    negative_count: int
    neutral_count: int
    accuracy: float
    avg_processing_time_ms: float
    recent_analyses: list[RecentAnalysisItem]
