"""Analytics aggregation service for chart data."""

from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.models import Prediction
from app.schemas.analytics import (
    AnalyticsResponse,
    ConfidenceDistributionItem,
    DailyTrendItem,
    SentimentDistributionItem,
    SourceBreakdownItem,
)
from app.utils.sentiment_utils import get_sentiment_color

CONFIDENCE_BUCKETS = [
    ("0.0-0.2", 0.0, 0.2),
    ("0.2-0.4", 0.2, 0.4),
    ("0.4-0.6", 0.4, 0.6),
    ("0.6-0.8", 0.6, 0.8),
    ("0.8-1.0", 0.8, 1.01),
]


class AnalyticsService:
    """Service layer for analytics/chart data."""

    @staticmethod
    def get_analytics(db: Session, days: int = 30) -> AnalyticsResponse:
        """
        Build sentiment distribution, source breakdown, daily trend, and confidence histogram.
        """
        cutoff = datetime.utcnow() - timedelta(days=days)

        sentiment_counts = (
            db.query(Prediction.prediction, func.count(Prediction.id))
            .filter(Prediction.created_at >= cutoff)
            .group_by(Prediction.prediction)
            .all()
        )
        sentiment_map = {label: count for label, count in sentiment_counts}

        sentiment_distribution = [
            SentimentDistributionItem(
                name=label.capitalize(),
                value=sentiment_map.get(label, 0),
                color=get_sentiment_color(label),
            )
            for label in ("positive", "negative", "neutral")
        ]

        source_rows = (
            db.query(Prediction.source, Prediction.prediction, func.count(Prediction.id))
            .filter(Prediction.created_at >= cutoff)
            .group_by(Prediction.source, Prediction.prediction)
            .all()
        )

        source_map: dict[str, dict[str, int]] = {}
        for source, prediction, count in source_rows:
            source_map.setdefault(source, {"positive": 0, "negative": 0, "neutral": 0})
            source_map[source][prediction] = count

        source_breakdown = [
            SourceBreakdownItem(
                source=source,
                positive=counts["positive"],
                negative=counts["negative"],
                neutral=counts["neutral"],
            )
            for source, counts in sorted(source_map.items())
        ]

        daily_rows = (
            db.query(
                func.date(Prediction.created_at).label("day"),
                Prediction.prediction,
                func.count(Prediction.id),
            )
            .filter(Prediction.created_at >= cutoff)
            .group_by("day", Prediction.prediction)
            .order_by("day")
            .all()
        )

        trend_map: dict[str, dict[str, int]] = {}
        for day, prediction, count in daily_rows:
            date_str = str(day)
            trend_map.setdefault(date_str, {"positive": 0, "negative": 0, "neutral": 0})
            trend_map[date_str][prediction] = count

        daily_trend = [
            DailyTrendItem(
                date=date,
                positive=counts["positive"],
                negative=counts["negative"],
                neutral=counts["neutral"],
            )
            for date, counts in sorted(trend_map.items())
        ]

        all_confidences = [
            row[0]
            for row in db.query(Prediction.confidence)
            .filter(Prediction.created_at >= cutoff)
            .all()
        ]

        confidence_distribution = []
        for label, low, high in CONFIDENCE_BUCKETS:
            count = sum(1 for c in all_confidences if low <= c < high)
            confidence_distribution.append(ConfidenceDistributionItem(range=label, count=count))

        return AnalyticsResponse(
            sentiment_distribution=sentiment_distribution,
            source_breakdown=source_breakdown,
            daily_trend=daily_trend,
            confidence_distribution=confidence_distribution,
        )
