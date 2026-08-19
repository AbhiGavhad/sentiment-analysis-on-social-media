"""Dedicated Reddit analysis route."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.analysis import AnalysisResponse, RedditAnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter()


@router.post("", response_model=AnalysisResponse)
def analyze_reddit(request: RedditAnalyzeRequest, db: Session = Depends(get_db)):
    """POST /reddit — Analyze comments from a Reddit post URL."""
    return AnalysisService.analyze(db, query=request.url, comment_limit=request.limit)
