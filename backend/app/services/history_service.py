"""History CRUD and query service."""

import math

from sqlalchemy.orm import Session

from app.database.models import Prediction
from app.schemas.history import HistoryItem, HistoryResponse

ALLOWED_SORT_COLUMNS = {"created_at", "confidence", "prediction", "source", "id"}


class HistoryService:
    """Service layer for prediction history."""

    @staticmethod
    def get_history(
        db: Session,
        page: int = 1,
        page_size: int = 10,
        search: str | None = None,
        prediction: str | None = None,
        source: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> HistoryResponse:
        """Fetch paginated, filterable prediction history."""
        query = db.query(Prediction)

        if search:
            query = query.filter(Prediction.input_text.ilike(f"%{search}%"))
        if prediction:
            query = query.filter(Prediction.prediction == prediction)
        if source:
            query = query.filter(Prediction.source == source)

        sort_column = sort_by if sort_by in ALLOWED_SORT_COLUMNS else "created_at"
        order_col = getattr(Prediction, sort_column)
        query = query.order_by(order_col.desc() if sort_order == "desc" else order_col.asc())

        total = query.count()
        total_pages = max(1, math.ceil(total / page_size)) if total else 1
        page = min(page, total_pages) if total else 1

        items = query.offset((page - 1) * page_size).limit(page_size).all()

        return HistoryResponse(
            items=[HistoryItem.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @staticmethod
    def delete_record(db: Session, record_id: int) -> bool:
        """Delete a prediction record by ID. Returns True if deleted."""
        record = db.query(Prediction).filter(Prediction.id == record_id).first()
        if not record:
            return False
        db.delete(record)
        db.commit()
        return True
