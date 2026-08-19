"""Reddit RSS fetching and batch sentiment analysis."""

import re

import feedparser
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.prediction import RedditResponse
from app.services.prediction_service import PredictionService
from app.utils.text_processing import remove_html

REDDIT_RSS_PATTERN = re.compile(r"^https?://(www\.)?reddit\.com/", re.IGNORECASE)


class RedditService:
    """Service layer for Reddit RSS integration."""

    @staticmethod
    def _validate_rss_url(rss_url: str) -> str:
        url = rss_url.strip()
        if not REDDIT_RSS_PATTERN.match(url):
            raise HTTPException(status_code=400, detail="URL must be a valid Reddit RSS feed")
        if not url.endswith((".rss", ".xml")):
            if url.endswith("/"):
                url = f"{url}.rss"
            else:
                url = f"{url}/.rss"
        return url

    @staticmethod
    def _extract_post_text(entry) -> str:
        title = getattr(entry, "title", "") or ""
        summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
        summary = remove_html(summary)
        combined = f"{title}. {summary}".strip()
        return combined if combined else title

    @staticmethod
    def analyze_rss_feed(db: Session, rss_url: str, limit: int = 10) -> RedditResponse:
        """
        Fetch Reddit RSS feed, extract post text, and analyze each entry.
        """
        normalized_url = RedditService._validate_rss_url(rss_url)

        try:
            feed = feedparser.parse(normalized_url)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to fetch RSS feed: {exc}") from exc

        if feed.bozo and not feed.entries:
            detail = str(getattr(feed, "bozo_exception", "Invalid or unreachable RSS feed"))
            raise HTTPException(status_code=400, detail=detail)

        entries = feed.entries[:limit]
        if not entries:
            raise HTTPException(status_code=400, detail="No posts found in the RSS feed")

        results = []
        for entry in entries:
            text = RedditService._extract_post_text(entry)
            if not text.strip():
                continue
            result = PredictionService.analyze_text(db, text=text, source="reddit")
            results.append(result)

        if not results:
            raise HTTPException(status_code=400, detail="No analyzable text found in RSS entries")

        return RedditResponse(
            rss_url=normalized_url,
            posts_analyzed=len(results),
            results=results,
        )
