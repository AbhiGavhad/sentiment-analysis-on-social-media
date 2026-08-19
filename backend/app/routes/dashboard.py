"""Dashboard route."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db)):
    """
    GET /dashboard — Aggregate stats and recent analyses.

    Returns total posts, sentiment counts, accuracy, processing time, and recent items.
    """
    return DashboardService.get_dashboard_data(db)
