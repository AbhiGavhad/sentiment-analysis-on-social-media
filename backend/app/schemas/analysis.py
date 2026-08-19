"""Pydantic schemas for unified sentiment analysis."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="Keyword or social post URL")

    @field_validator("query")
    @classmethod
    def strip_query(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Query cannot be empty")
        return cleaned


class RedditAnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=10, max_length=500)
    limit: int = Field(default=100, ge=1, le=500)


class TwitterAnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=10, max_length=500)
    limit: int = Field(default=50, ge=1, le=200)


class CommentSentiment(BaseModel):
    text: str
    positive_score: float
    negative_score: float
    neutral_score: float
    compound_score: float
    predicted_label: str


class KeywordFrequency(BaseModel):
    word: str
    count: int


class SentimentTrendPoint(BaseModel):
    index: int
    compound: float
    label: str


class ScoreDistributionBin(BaseModel):
    range_label: str
    count: int
    min_score: float
    max_score: float


class AnalysisSummary(BaseModel):
    total_comments: int
    positive_count: int
    negative_count: int
    neutral_count: int
    positive_percent: float
    negative_percent: float
    neutral_percent: float
    average_compound: float
    most_positive_comment: CommentSentiment | None
    most_negative_comment: CommentSentiment | None
    top_keywords: list[KeywordFrequency]


class AnalysisResponse(BaseModel):
    id: int
    input_type: str
    query: str
    source: str
    summary: AnalysisSummary
    comments: list[CommentSentiment]
    sentiment_trend: list[SentimentTrendPoint]
    score_distribution: list[ScoreDistributionBin]
    created_at: datetime
    processing_time_ms: float


class AnalysisHistoryItem(BaseModel):
    id: int
    input_type: str
    query: str
    source: str
    total_comments: int
    positive_percent: float
    negative_percent: float
    neutral_percent: float
    average_compound: float
    created_at: datetime


class AnalysisHistoryResponse(BaseModel):
    items: list[AnalysisHistoryItem]
    total: int
    page: int
    page_size: int
    total_pages: int
