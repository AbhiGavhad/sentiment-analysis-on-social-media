"""Analysis history routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import AnalysisSession
from app.schemas.analysis import AnalysisHistoryResponse, AnalysisResponse
from app.services.analysis_service import AnalysisService

router = APIRouter()


@router.get("", response_model=AnalysisHistoryResponse)
def get_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """GET /history — Paginated list of past analyses."""
    return AnalysisService.get_history(db, page=page, page_size=page_size)


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_history_detail(analysis_id: int, db: Session = Depends(get_db)):
    """GET /history/{id} — Full analysis result by ID."""
    return AnalysisService.get_by_id(db, analysis_id)


@router.delete("/{analysis_id}")
def delete_history(analysis_id: int, db: Session = Depends(get_db)):
    """DELETE /history/{id} — Remove an analysis record."""
    record = db.get(AnalysisSession, analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found")
    db.delete(record)
    db.commit()
    return {"message": "Analysis deleted", "id": analysis_id}
