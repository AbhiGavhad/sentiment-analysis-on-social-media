"""VADER Sentiment Analyzer — primary classification model."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from app.config import get_settings
from app.ml.base_model import BaseSentimentModel, SentimentScores

settings = get_settings()


class VaderAnalyzer:
    """Low-level VADER wrapper."""

    _analyzer: SentimentIntensityAnalyzer | None = None

    @classmethod
    def get_analyzer(cls) -> SentimentIntensityAnalyzer:
        if cls._analyzer is None:
            cls._analyzer = SentimentIntensityAnalyzer()
        return cls._analyzer

    @classmethod
    def analyze(cls, text: str) -> dict:
        if not settings.vader_enabled:
            return {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}
        return cls.get_analyzer().polarity_scores(text)

    @classmethod
    def compound_to_label(cls, compound: float) -> str:
        if compound >= 0.05:
            return "positive"
        if compound <= -0.05:
            return "negative"
        return "neutral"


class VaderSentimentModel(BaseSentimentModel):
    """VADER implementation of BaseSentimentModel."""

    name = "vader"

    def predict(self, text: str) -> SentimentScores:
        scores = VaderAnalyzer.analyze(text)
        compound = float(scores["compound"])
        return SentimentScores(
            positive=float(scores["pos"]),
            negative=float(scores["neg"]),
            neutral=float(scores["neu"]),
            compound=compound,
            label=VaderAnalyzer.compound_to_label(compound),
        )
