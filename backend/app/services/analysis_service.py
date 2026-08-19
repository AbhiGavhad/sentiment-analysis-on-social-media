"""Unified sentiment analysis orchestration."""

import json
import math
from collections import Counter
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models import AnalysisSession
from app.ml.model_registry import ModelRegistry
from app.ml.preprocessor import extract_keywords, preprocess_text
from app.schemas.analysis import (
    AnalysisHistoryItem,
    AnalysisHistoryResponse,
    AnalysisResponse,
    AnalysisSummary,
    CommentSentiment,
    KeywordFrequency,
    ScoreDistributionBin,
    SentimentTrendPoint,
)
from app.services.reddit_comment_service import RedditCommentFetcher
from app.services.twitter_service import TwitterService
from app.utils.input_detector import InputType, detect_input_type
from app.utils.timing import timer


class AnalysisService:
    """Fetch social comments and run VADER-based batch sentiment analysis."""

    SCORE_BINS = [
        (-1.0, -0.6, "Very Negative"),
        (-0.6, -0.2, "Negative"),
        (-0.2, 0.2, "Neutral"),
        (0.2, 0.6, "Positive"),
        (0.6, 1.0, "Very Positive"),
    ]

    @staticmethod
    def _analyze_comments(texts: list[str]) -> list[CommentSentiment]:
        scores_list = ModelRegistry.predict_batch(texts)
        return [
            CommentSentiment(
                text=text,
                positive_score=round(scores.positive, 4),
                negative_score=round(scores.negative, 4),
                neutral_score=round(scores.neutral, 4),
                compound_score=round(scores.compound, 4),
                predicted_label=scores.label,
            )
            for text, scores in zip(texts, scores_list)
        ]

    @classmethod
    def _build_summary(cls, comments: list[CommentSentiment]) -> AnalysisSummary:
        total = len(comments)
        positive = sum(1 for c in comments if c.predicted_label == "positive")
        negative = sum(1 for c in comments if c.predicted_label == "negative")
        neutral = sum(1 for c in comments if c.predicted_label == "neutral")

        def pct(count: int) -> float:
            return round((count / total) * 100, 2) if total else 0.0

        avg_compound = round(sum(c.compound_score for c in comments) / total, 4) if total else 0.0
        most_positive = max(comments, key=lambda c: c.compound_score) if comments else None
        most_negative = min(comments, key=lambda c: c.compound_score) if comments else None

        keyword_pairs = extract_keywords([c.text for c in comments], top_n=20)
        top_keywords = [KeywordFrequency(word=w, count=c) for w, c in keyword_pairs]

        return AnalysisSummary(
            total_comments=total,
            positive_count=positive,
            negative_count=negative,
            neutral_count=neutral,
            positive_percent=pct(positive),
            negative_percent=pct(negative),
            neutral_percent=pct(neutral),
            average_compound=avg_compound,
            most_positive_comment=most_positive,
            most_negative_comment=most_negative,
            top_keywords=top_keywords,
        )

    @classmethod
    def _build_trend(cls, comments: list[CommentSentiment]) -> list[SentimentTrendPoint]:
        return [
            SentimentTrendPoint(index=i + 1, compound=c.compound_score, label=c.predicted_label)
            for i, c in enumerate(comments)
        ]

    @classmethod
    def _build_distribution(cls, comments: list[CommentSentiment]) -> list[ScoreDistributionBin]:
        def in_bin(score: float, min_score: float, max_score: float, label: str) -> bool:
            if label == "Very Negative":
                return score <= max_score
            if label == "Very Positive":
                return score >= min_score
            return min_score < score <= max_score

        bins = []
        for min_score, max_score, label in cls.SCORE_BINS:
            count = sum(1 for c in comments if in_bin(c.compound_score, min_score, max_score, label))
            bins.append(
                ScoreDistributionBin(
                    range_label=label,
                    count=count,
                    min_score=min_score,
                    max_score=max_score,
                )
            )
        return bins

    @classmethod
    def _fetch_comments(cls, input_type: InputType, query: str, limit: int | None = None) -> tuple[list[str], str]:
        from app.config import get_settings

        fetch_limit = limit or get_settings().reddit_comment_fetch_limit
        post_limit = get_settings().reddit_post_limit

        if input_type == InputType.KEYWORD:
            return (
                RedditCommentFetcher.search_keyword(
                    query, post_limit=post_limit, comment_limit=fetch_limit
                ),
                "reddit",
            )
        if input_type == InputType.REDDIT_URL:
            return RedditCommentFetcher.fetch_post_comments(query, limit=fetch_limit), "reddit"
        if input_type == InputType.TWITTER_URL:
            return TwitterService.fetch_replies(query, limit=fetch_limit), "twitter"
        raise HTTPException(status_code=400, detail="Unsupported input type")

    @classmethod
    def analyze(
        cls,
        db: Session,
        query: str,
        comment_limit: int | None = None,
    ) -> AnalysisResponse:
        with timer() as elapsed:
            try:
                input_type = detect_input_type(query)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

            raw_comments, source = cls._fetch_comments(input_type, query, limit=comment_limit)
            unique_comments = list(dict.fromkeys(c.strip() for c in raw_comments if c and c.strip()))

            if not unique_comments:
                raise HTTPException(status_code=404, detail="No comments available for analysis")

            analyzed = cls._analyze_comments(unique_comments)
            summary = cls._build_summary(analyzed)
            trend = cls._build_trend(analyzed)
            distribution = cls._build_distribution(analyzed)

            processing_ms = round(elapsed(), 2)

            record = AnalysisSession(
                input_type=input_type.value,
                query=query.strip(),
                source=source,
                total_comments=summary.total_comments,
                positive_count=summary.positive_count,
                negative_count=summary.negative_count,
                neutral_count=summary.neutral_count,
                positive_percent=summary.positive_percent,
                negative_percent=summary.negative_percent,
                neutral_percent=summary.neutral_percent,
                average_compound=summary.average_compound,
                results_json=json.dumps([c.model_dump() for c in analyzed]),
                processing_time_ms=processing_ms,
                created_at=datetime.utcnow(),
            )
            db.add(record)
            db.commit()
            db.refresh(record)

        return AnalysisResponse(
            id=record.id,
            input_type=input_type.value,
            query=query.strip(),
            source=source,
            summary=summary,
            comments=analyzed,
            sentiment_trend=trend,
            score_distribution=distribution,
            created_at=record.created_at,
            processing_time_ms=processing_ms,
        )

    @classmethod
    def get_by_id(cls, db: Session, analysis_id: int) -> AnalysisResponse:
        record = db.get(AnalysisSession, analysis_id)
        if not record:
            raise HTTPException(status_code=404, detail="Analysis not found")

        comments_data = json.loads(record.results_json)
        analyzed = [CommentSentiment(**item) for item in comments_data]
        summary = cls._build_summary(analyzed)

        return AnalysisResponse(
            id=record.id,
            input_type=record.input_type,
            query=record.query,
            source=record.source,
            summary=summary,
            comments=analyzed,
            sentiment_trend=cls._build_trend(analyzed),
            score_distribution=cls._build_distribution(analyzed),
            created_at=record.created_at,
            processing_time_ms=record.processing_time_ms,
        )

    @classmethod
    def get_history(
        cls,
        db: Session,
        page: int = 1,
        page_size: int = 10,
    ) -> AnalysisHistoryResponse:
        query = db.query(AnalysisSession).order_by(AnalysisSession.created_at.desc())
        total = query.count()
        total_pages = max(1, math.ceil(total / page_size))
        records = query.offset((page - 1) * page_size).limit(page_size).all()

        items = [
            AnalysisHistoryItem(
                id=r.id,
                input_type=r.input_type,
                query=r.query,
                source=r.source,
                total_comments=r.total_comments,
                positive_percent=r.positive_percent,
                negative_percent=r.negative_percent,
                neutral_percent=r.neutral_percent,
                average_compound=r.average_compound,
                created_at=r.created_at,
            )
            for r in records
        ]

        return AnalysisHistoryResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
