"""Pydantic schemas for analytics endpoints."""

from pydantic import BaseModel, Field


class SentimentDistributionItem(BaseModel):
    name: str
    value: int
    color: str


class SourceBreakdownItem(BaseModel):
    source: str
    positive: int
    negative: int
    neutral: int


class DailyTrendItem(BaseModel):
    date: str
    positive: int
    negative: int
    neutral: int


class ConfidenceDistributionItem(BaseModel):
    range: str
    count: int


class AnalyticsResponse(BaseModel):
    sentiment_distribution: list[SentimentDistributionItem]
    source_breakdown: list[SourceBreakdownItem]
    daily_trend: list[DailyTrendItem]
    confidence_distribution: list[ConfidenceDistributionItem]


class AnalyticsQueryParams(BaseModel):
    days: int = Field(default=30, ge=1, le=365)
