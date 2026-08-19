"""Analysis API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.analysis import AnalysisResponse, AnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter()


@router.post("", response_model=AnalysisResponse)
def analyze_input(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    POST /analyze — Auto-detect keyword vs Reddit URL vs X URL, fetch comments, analyze.
    """
    return AnalysisService.analyze(db, query=request.query)


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    """GET /analyze/{id} — Retrieve a previous analysis by ID."""
    return AnalysisService.get_by_id(db, analysis_id)
