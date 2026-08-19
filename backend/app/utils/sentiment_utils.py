"""Sentiment label and emoji utilities."""

SENTIMENT_EMOJI = {
    "positive": "😊",
    "negative": "😞",
    "neutral": "😐",
}

SENTIMENT_COLORS = {
    "positive": "#22c55e",
    "negative": "#ef4444",
    "neutral": "#6b7280",
}


def get_sentiment_emoji(prediction: str) -> str:
    return SENTIMENT_EMOJI.get(prediction.lower(), "😐")


def get_sentiment_color(prediction: str) -> str:
    return SENTIMENT_COLORS.get(prediction.lower(), "#6b7280")
