"""Fetch Reddit posts via RSS only (no JSON API — avoids 403/429 and extra latency)."""

import hashlib
import logging
import re
import time
from typing import Any
from urllib.parse import quote, urlparse

import feedparser
import httpx
from fastapi import HTTPException

from app.config import get_settings
from app.utils.text_processing import cleanup_whitespace, remove_html

logger = logging.getLogger(__name__)

MAX_ITEMS = 25

REDDIT_POST_PATTERN = re.compile(
    r"https?://(www\.|old\.|np\.)?reddit\.com/r/(?P<sub>[\w-]+)/comments/(?P<post_id>[\w]+)",
    re.IGNORECASE,
)

SUBREDDIT_PATTERN = re.compile(
    r"^r/(?P<sub>[\w-]+)$|^/(?P<sub2>[\w-]+)$",
    re.IGNORECASE,
)

_rss_cache: dict[str, tuple[float, feedparser.FeedParserDict]] = {}
_last_request_at: float = 0.0


class RedditCommentFetcher:
    """RSS-only Reddit fetcher — one feed request, up to 25 post texts."""

    @staticmethod
    def _resolve_limit(limit: int | None) -> int:
        settings = get_settings()
        resolved = limit or settings.reddit_comment_fetch_limit
        return min(max(resolved, 1), MAX_ITEMS)

    @staticmethod
    def _headers() -> dict[str, str]:
        settings = get_settings()
        return {
            "User-Agent": settings.reddit_user_agent,
            "Accept": "application/atom+xml, application/rss+xml, text/xml, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
        }

    @classmethod
    def _throttle(cls) -> None:
        global _last_request_at
        settings = get_settings()
        interval = max(settings.reddit_request_interval_seconds, 0.0)
        if interval <= 0:
            return
        elapsed = time.monotonic() - _last_request_at
        if elapsed < interval:
            time.sleep(interval - elapsed)

    @classmethod
    def _cache_get(cls, url: str) -> feedparser.FeedParserDict | None:
        settings = get_settings()
        if not settings.reddit_rss_cache_enabled:
            return None
        cached = _rss_cache.get(url)
        if not cached:
            return None
        fetched_at, feed = cached
        if time.monotonic() - fetched_at > settings.reddit_rss_cache_ttl_seconds:
            _rss_cache.pop(url, None)
            return None
        logger.debug("RSS cache hit: %s", url)
        return feed

    @classmethod
    def _cache_set(cls, url: str, feed: feedparser.FeedParserDict) -> None:
        settings = get_settings()
        if not settings.reddit_rss_cache_enabled:
            return
        _rss_cache[url] = (time.monotonic(), feed)

    @classmethod
    def _http_get(cls, url: str) -> httpx.Response:
        global _last_request_at
        settings = get_settings()
        headers = cls._headers()
        targets = [url]
        if "www.reddit.com" in url:
            targets.append(url.replace("www.reddit.com", "old.reddit.com"))
        elif "old.reddit.com" in url:
            targets.append(url.replace("old.reddit.com", "www.reddit.com"))

        last_error: Exception | None = None
        max_retries = max(settings.reddit_rss_max_retries, 1)

        for target in targets:
            for attempt in range(max_retries):
                cls._throttle()
                try:
                    with httpx.Client(timeout=30.0, headers=headers, follow_redirects=True) as client:
                        response = client.get(target)
                    _last_request_at = time.monotonic()

                    if response.status_code == 429:
                        if attempt < max_retries - 1:
                            wait = min(2 ** (attempt + 1), 30)
                            logger.warning("Reddit 429 on %s — retry in %ss", target, wait)
                            time.sleep(wait)
                            continue
                        raise HTTPException(
                            status_code=429,
                            detail="Reddit rate limit reached. Wait a minute and try again.",
                        )

                    if response.status_code in (403, 404):
                        last_error = httpx.HTTPStatusError(
                            f"{response.status_code}", request=response.request, response=response
                        )
                        break

                    response.raise_for_status()
                    return response
                except HTTPException:
                    raise
                except Exception as exc:
                    last_error = exc
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue

        raise HTTPException(
            status_code=502,
            detail=f"Reddit RSS request failed: {last_error}",
        ) from last_error

    @classmethod
    def _fetch_rss(cls, url: str) -> feedparser.FeedParserDict:
        cached = cls._cache_get(url)
        if cached is not None:
            return cached

        response = cls._http_get(url)
        feed = feedparser.parse(response.text)
        if not feed.entries:
            raise HTTPException(status_code=404, detail="Reddit RSS feed returned no entries")

        cls._cache_set(url, feed)
        return feed

    @staticmethod
    def _keyword_to_rss_url(keyword: str, limit: int) -> str:
        cleaned = keyword.strip().lstrip("#")
        sub_match = SUBREDDIT_PATTERN.match(cleaned)
        if sub_match:
            sub = sub_match.group("sub") or sub_match.group("sub2")
            return f"https://www.reddit.com/r/{sub}/.rss?limit={limit}"
        return (
            f"https://www.reddit.com/search.rss?q={quote(cleaned)}"
            f"&sort=relevance&limit={limit}"
        )

    @staticmethod
    def _entry_to_text(entry: Any) -> str:
        title = getattr(entry, "title", "") or ""
        summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
        if not summary and getattr(entry, "content", None):
            summary = entry.content[0].get("value", "")
        summary = remove_html(summary)
        combined = cleanup_whitespace(f"{title}. {summary}")
        return combined if combined else cleanup_whitespace(title)

    @classmethod
    def _texts_from_feed(cls, feed: feedparser.FeedParserDict, limit: int) -> list[str]:
        texts: list[str] = []
        seen: set[str] = set()
        for entry in feed.entries[:limit]:
            text = cls._entry_to_text(entry)
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if text and digest not in seen:
                seen.add(digest)
                texts.append(text)
        return texts

    @classmethod
    def search_keyword(
        cls,
        keyword: str,
        post_limit: int | None = None,
        comment_limit: int | None = None,
    ) -> list[str]:
        """Discover posts via RSS and return post title + summary text (max 25)."""
        limit = cls._resolve_limit(comment_limit or post_limit)
        rss_url = cls._keyword_to_rss_url(keyword, limit)
        logger.info("Fetching Reddit RSS: %s", rss_url)
        feed = cls._fetch_rss(rss_url)
        texts = cls._texts_from_feed(feed, limit)
        if not texts:
            raise HTTPException(
                status_code=404,
                detail=f"No Reddit posts found for keyword: {keyword}",
            )
        logger.info("RSS returned %d posts for keyword %r", len(texts), keyword)
        return texts

    @classmethod
    def fetch_post_comments(cls, post_url: str, limit: int = MAX_ITEMS) -> list[str]:
        """Fetch single post content via RSS (no comment thread without JSON API)."""
        match = REDDIT_POST_PATTERN.match(post_url.strip())
        if not match:
            raise HTTPException(status_code=400, detail="Invalid Reddit post URL")

        url = post_url.strip().rstrip("/")
        rss_url = url if url.endswith(".rss") else f"{url}/.rss"
        feed = cls._fetch_rss(rss_url)
        texts = cls._texts_from_feed(feed, cls._resolve_limit(limit))
        if not texts:
            raise HTTPException(status_code=404, detail="No content found for this Reddit post")
        return texts
