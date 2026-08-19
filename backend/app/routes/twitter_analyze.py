"""Dedicated X/Twitter analysis route."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.analysis import AnalysisResponse, TwitterAnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter()


@router.post("", response_model=AnalysisResponse)
def analyze_twitter(request: TwitterAnalyzeRequest, db: Session = Depends(get_db)):
    """POST /twitter — Analyze replies from an X/Twitter post URL."""
    return AnalysisService.analyze(db, query=request.url, comment_limit=request.limit)
