"""Detect whether user input is a keyword, Reddit URL, or X/Twitter URL."""

import re
from enum import Enum

REDDIT_URL_PATTERN = re.compile(
    r"^https?://(www\.|old\.|np\.)?reddit\.com/r/[\w-]+/comments/[\w]+",
    re.IGNORECASE,
)
TWITTER_URL_PATTERN = re.compile(
    r"^https?://(www\.)?(twitter\.com|x\.com)/[\w]+/status/\d+",
    re.IGNORECASE,
)
GENERIC_URL_PATTERN = re.compile(r"^https?://", re.IGNORECASE)


class InputType(str, Enum):
    KEYWORD = "keyword"
    REDDIT_URL = "reddit_url"
    TWITTER_URL = "twitter_url"


def detect_input_type(raw_input: str) -> InputType:
    """
    Classify trimmed user input into keyword, Reddit post URL, or X/Twitter post URL.
    """
    value = raw_input.strip()
    if not value:
        raise ValueError("Input cannot be empty")

    if REDDIT_URL_PATTERN.match(value):
        return InputType.REDDIT_URL

    if TWITTER_URL_PATTERN.match(value):
        return InputType.TWITTER_URL

    if GENERIC_URL_PATTERN.match(value):
        raise ValueError(
            "Unsupported URL. Provide a Reddit post URL, X/Twitter post URL, or a keyword."
        )

    if len(value) > 200:
        raise ValueError("Keyword is too long. Maximum 200 characters.")

    return InputType.KEYWORD
