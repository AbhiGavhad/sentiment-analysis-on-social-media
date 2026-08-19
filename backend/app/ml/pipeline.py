"""End-to-end ML inference pipeline."""

from app.ml.predictor import SentimentPredictor
from app.ml.preprocessor import preprocess_text
from app.ml.vader_analyzer import VaderAnalyzer
from app.ml.vectorizer import TfidfVectorizerService


def run_sentiment_pipeline(text: str) -> tuple[str, float, float | None]:
    """
    Analyze text using ML model with VADER enrichment.

    Returns:
        Tuple of (prediction, confidence, vader_compound)
    """
    vader_scores = VaderAnalyzer.analyze(text)
    vader_compound = vader_scores["compound"]

    if SentimentPredictor.is_available() and TfidfVectorizerService.is_available():
        cleaned = preprocess_text(text)
        if cleaned:
            features = TfidfVectorizerService.transform(cleaned)
            prediction, confidence = SentimentPredictor.predict(features)
            return prediction, confidence, vader_compound

    prediction = VaderAnalyzer.compound_to_label(vader_compound)
    confidence = min(abs(vader_compound), 1.0)
    if confidence < 0.1:
        confidence = 0.5
    return prediction, confidence, vader_compound
