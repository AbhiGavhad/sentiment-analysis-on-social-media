"""Pydantic schemas for history endpoints."""

from datetime import datetime

from pydantic import BaseModel, Field


class HistoryItem(BaseModel):
    id: int
    source: str
    input_text: str
    prediction: str
    confidence: float
    vader_compound: float | None = None
    processing_time_ms: float
    created_at: datetime

    model_config = {"from_attributes": True}


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class HistoryQueryParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
    search: str | None = None
    prediction: str | None = Field(default=None, pattern="^(positive|negative|neutral)$")
    source: str | None = Field(default=None, pattern="^(reddit|twitter|custom_text)$")
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")


class DeleteResponse(BaseModel):
    message: str
    id: int
