"""Logistic Regression sentiment predictor."""

from pathlib import Path

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression

from app.config import get_settings

settings = get_settings()

LABEL_TO_SENTIMENT = {0: "negative", 1: "neutral", 2: "positive"}
SENTIMENT_TO_LABEL = {v: k for k, v in LABEL_TO_SENTIMENT.items()}


class SentimentPredictor:
    """Load pickled classifier and predict sentiment with confidence."""

    _model: LogisticRegression | None = None

    @classmethod
    def model_path(cls) -> Path:
        return settings.resolved_model_path

    @classmethod
    def is_available(cls) -> bool:
        return cls.model_path().exists()

    @classmethod
    def load(cls) -> LogisticRegression:
        """Load trained model from pickle file."""
        if cls._model is None:
            path = cls.model_path()
            if not path.exists():
                raise FileNotFoundError(f"Sentiment model not found at {path}")
            cls._model = joblib.load(path)
        return cls._model

    @classmethod
    def predict(cls, features) -> tuple[str, float]:
        """
        Predict sentiment label and confidence score.

        Returns:
            Tuple of (prediction_label, confidence)
        """
        model = cls.load()
        probabilities = model.predict_proba(features)[0]
        predicted_idx = int(np.argmax(probabilities))
        confidence = float(probabilities[predicted_idx])

        if hasattr(model, "classes_"):
            label = int(model.classes_[predicted_idx])
        else:
            label = predicted_idx

        sentiment = LABEL_TO_SENTIMENT.get(label, "neutral")
        return sentiment, confidence

    @classmethod
    def save(cls, model: LogisticRegression, path: Path | None = None) -> Path:
        """Persist classifier to disk and cache in memory."""
        target = path or cls.model_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, target)
        cls._model = model
        return target

    @classmethod
    def reset(cls) -> None:
        cls._model = None
