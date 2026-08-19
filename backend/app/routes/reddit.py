"""Reddit RSS route."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.prediction import RedditRequest, RedditResponse
from app.services.reddit_service import RedditService

router = APIRouter()


@router.post("", response_model=RedditResponse)
def analyze_reddit_feed(request: RedditRequest, db: Session = Depends(get_db)):
    """
    POST /reddit — Fetch Reddit RSS feed and analyze posts.

    Parses RSS entries, runs sentiment analysis on each post, and stores results.
    """
    return RedditService.analyze_rss_feed(db, rss_url=request.rss_url, limit=request.limit)
