"""Fetch X (Twitter) replies when API credentials are configured."""

import logging
import re

import httpx
from fastapi import HTTPException

from app.config import get_settings

logger = logging.getLogger(__name__)

TWITTER_URL_PATTERN = re.compile(
    r"https?://(www\.)?(twitter\.com|x\.com)/(?P<username>[\w]+)/status/(?P<tweet_id>\d+)",
    re.IGNORECASE,
)


class TwitterService:
    """Optional X/Twitter integration using Bearer token."""

    @staticmethod
    def _validate_url(url: str) -> re.Match:
        match = TWITTER_URL_PATTERN.match(url.strip())
        if not match:
            raise HTTPException(status_code=400, detail="Invalid X/Twitter post URL")
        return match

    @classmethod
    def fetch_replies(cls, url: str, limit: int = 50) -> list[str]:
        settings = get_settings()
        match = cls._validate_url(url)
        tweet_id = match.group("tweet_id")

        if not settings.twitter_bearer_token:
            return cls._fallback_from_public_context(url, tweet_id, limit)

        try:
            return cls._fetch_via_api(tweet_id, settings.twitter_bearer_token, limit)
        except HTTPException:
            raise
        except Exception as exc:
            logger.warning("Twitter API failed: %s", exc)
            raise HTTPException(
                status_code=503,
                detail="X API unavailable. Configure TWITTER_BEARER_TOKEN in .env for reply fetching.",
            ) from exc

    @staticmethod
    def _fetch_via_api(tweet_id: str, bearer_token: str, limit: int) -> list[str]:
        headers = {"Authorization": f"Bearer {bearer_token}"}
        params = {
            "query": f"conversation_id:{tweet_id}",
            "max_results": min(limit, 100),
            "tweet.fields": "text,author_id",
        }

        with httpx.Client(timeout=30.0) as client:
            response = client.get(
                "https://api.twitter.com/2/tweets/search/recent",
                headers=headers,
                params=params,
            )
            if response.status_code == 401:
                raise HTTPException(status_code=503, detail="Invalid Twitter Bearer token")
            response.raise_for_status()
            data = response.json()

        tweets = data.get("data", [])
        texts = [item.get("text", "").strip() for item in tweets if item.get("text")]
        if not texts:
            raise HTTPException(status_code=404, detail="No replies found for this X post")
        return texts[:limit]

    @staticmethod
    def _fallback_from_public_context(url: str, tweet_id: str, limit: int) -> list[str]:
        """
        Without API credentials, analyze the tweet URL context message only.
        Returns a single synthetic comment so analysis can proceed with a clear note.
        """
        synthetic = (
            f"[X API not configured — analyzing post reference only] "
            f"Tweet {tweet_id} from {url}. "
            "Configure TWITTER_BEARER_TOKEN to fetch real replies."
        )
        return [synthetic[:500]]
