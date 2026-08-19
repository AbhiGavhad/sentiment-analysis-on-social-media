"""Dashboard aggregation service."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.models import ModelMetadata, Prediction
from app.schemas.dashboard import DashboardResponse, RecentAnalysisItem


class DashboardService:
    """Service layer for dashboard statistics."""

    @staticmethod
    def get_dashboard_data(db: Session) -> DashboardResponse:
        """
        Aggregate prediction counts, accuracy, processing time, and recent analyses.
        """
        total = db.query(func.count(Prediction.id)).scalar() or 0

        counts = (
            db.query(Prediction.prediction, func.count(Prediction.id))
            .group_by(Prediction.prediction)
            .all()
        )
        count_map = {label: count for label, count in counts}

        avg_time = db.query(func.avg(Prediction.processing_time_ms)).scalar() or 0.0

        metadata = (
            db.query(ModelMetadata)
            .order_by(ModelMetadata.trained_at.desc())
            .first()
        )
        accuracy = metadata.accuracy if metadata else 0.0

        recent = (
            db.query(Prediction)
            .order_by(Prediction.created_at.desc())
            .limit(10)
            .all()
        )

        recent_analyses = [
            RecentAnalysisItem(
                id=r.id,
                source=r.source,
                input_text=r.input_text,
                prediction=r.prediction,
                confidence=r.confidence,
                created_at=r.created_at,
            )
            for r in recent
        ]

        return DashboardResponse(
            total_posts=total,
            positive_count=count_map.get("positive", 0),
            negative_count=count_map.get("negative", 0),
            neutral_count=count_map.get("neutral", 0),
            accuracy=round(accuracy, 4),
            avg_processing_time_ms=round(float(avg_time), 2),
            recent_analyses=recent_analyses,
        )
