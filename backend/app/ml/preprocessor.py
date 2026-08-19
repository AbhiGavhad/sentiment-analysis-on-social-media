"""
Text preprocessing pipeline for sentiment analysis.

Steps: lowercase, remove URLs/HTML/punctuation/emojis/numbers,
tokenization, stopword removal, lemmatization, whitespace cleanup.
"""

import logging
import re

from app.utils.text_processing import (
    cleanup_whitespace,
    remove_emojis,
    remove_html,
    remove_numbers,
    remove_punctuation,
    remove_urls,
)

logger = logging.getLogger(__name__)

TOKEN_PATTERN = re.compile(r"\b[a-zA-Z]{2,}\b")

BUILTIN_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "as",
    "by", "with", "from", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "do", "does", "did", "will", "would", "could", "should", "may",
    "might", "must", "shall", "can", "need", "this", "that", "these", "those", "i",
    "me", "my", "we", "our", "you", "your", "he", "him", "his", "she", "her", "it",
    "its", "they", "them", "their", "what", "which", "who", "whom", "when", "where",
    "why", "how", "all", "each", "every", "both", "few", "more", "most", "other",
    "some", "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too",
    "very", "just", "about", "into", "through", "during", "before", "after", "above",
    "below", "up", "down", "out", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "any", "if", "because", "until", "while", "although",
}

_nltk_ready = False
_use_nltk = False


def ensure_nltk_data() -> bool:
    global _nltk_ready, _use_nltk
    if _nltk_ready:
        return _use_nltk

    _nltk_ready = True
    try:
        import ssl

        import nltk

        try:
            import certifi

            ssl._create_default_https_context = lambda: ssl.create_default_context(
                cafile=certifi.where()
            )
        except ImportError:
            try:
                ssl._create_default_https_context = ssl._create_unverified_context
            except AttributeError:
                pass

        resources = [
            ("punkt", "tokenizers/punkt"),
            ("punkt_tab", "tokenizers/punkt_tab"),
            ("stopwords", "corpora/stopwords"),
            ("wordnet", "corpora/wordnet"),
            ("omw-1.4", "corpora/omw-1.4"),
        ]
        for resource, path in resources:
            try:
                nltk.data.find(path)
            except LookupError:
                nltk.download(resource, quiet=True)

        nltk.data.find("tokenizers/punkt_tab")
        _use_nltk = True
        logger.info("NLTK resources loaded successfully.")
    except Exception as exc:
        _use_nltk = False
        logger.warning("NLTK unavailable — using built-in preprocessing fallback: %s", exc)

    return _use_nltk


def _tokenize_regex(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


def _preprocess_with_nltk(text: str) -> str:
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    from nltk.tokenize import word_tokenize

    tokens = word_tokenize(text)
    stop = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()

    filtered = [
        lemmatizer.lemmatize(token.lower())
        for token in tokens
        if token.isalpha() and token.lower() not in stop and len(token) > 1
    ]
    return " ".join(filtered)


def _preprocess_fallback(text: str) -> str:
    tokens = _tokenize_regex(text)
    filtered = [token for token in tokens if token not in BUILTIN_STOPWORDS]
    return " ".join(filtered)


def preprocess_text(text: str) -> str:
    if not text or not text.strip():
        return ""

    cleaned = text.lower()
    cleaned = remove_urls(cleaned)
    cleaned = remove_html(cleaned)
    cleaned = remove_emojis(cleaned)
    cleaned = remove_punctuation(cleaned)
    cleaned = remove_numbers(cleaned)
    cleaned = cleanup_whitespace(cleaned)

    if ensure_nltk_data():
        try:
            return cleanup_whitespace(_preprocess_with_nltk(cleaned))
        except Exception as exc:
            logger.warning("NLTK preprocessing failed, using fallback: %s", exc)

    return cleanup_whitespace(_preprocess_fallback(cleaned))


def extract_keywords(texts: list[str], top_n: int = 20) -> list[tuple[str, int]]:
    """Extract most frequent lemmatized keywords across comment texts."""
    from collections import Counter

    counter: Counter[str] = Counter()
    for text in texts:
        processed = preprocess_text(text)
        counter.update(processed.split())

    return counter.most_common(top_n)
