"""TF-IDF vectorizer loading and transformation."""

from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config import get_settings

settings = get_settings()


class TfidfVectorizerService:
    """Load pickled TF-IDF vectorizer and transform text."""

    _vectorizer: TfidfVectorizer | None = None

    @classmethod
    def model_path(cls) -> Path:
        return settings.resolved_vectorizer_path

    @classmethod
    def is_available(cls) -> bool:
        return cls.model_path().exists()

    @classmethod
    def load(cls) -> TfidfVectorizer:
        """Load vectorizer from pickle file."""
        if cls._vectorizer is None:
            path = cls.model_path()
            if not path.exists():
                raise FileNotFoundError(f"TF-IDF vectorizer not found at {path}")
            cls._vectorizer = joblib.load(path)
        return cls._vectorizer

    @classmethod
    def transform(cls, text: str):
        """Transform preprocessed text to TF-IDF feature vector."""
        vectorizer = cls.load()
        return vectorizer.transform([text])

    @classmethod
    def save(cls, vectorizer: TfidfVectorizer, path: Path | None = None) -> Path:
        """Persist vectorizer to disk and cache in memory."""
        target = path or cls.model_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(vectorizer, target)
        cls._vectorizer = vectorizer
        return target

    @classmethod
    def reset(cls) -> None:
        cls._vectorizer = None
