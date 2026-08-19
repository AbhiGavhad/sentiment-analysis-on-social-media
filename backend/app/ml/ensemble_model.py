"""Ensemble sentiment model — BERT + VADER + TF-IDF Logistic Regression."""

from app.ml.base_model import BaseSentimentModel, SentimentScores
from app.ml.bert_analyzer import BertSentimentAnalyzer
from app.ml.predictor import SentimentPredictor
from app.ml.preprocessor import preprocess_text
from app.ml.vectorizer import TfidfVectorizerService
from app.ml.vader_analyzer import VaderAnalyzer, VaderSentimentModel

LABEL_TO_SCORE = {"negative": -1.0, "neutral": 0.0, "positive": 1.0}


class EnsembleSentimentModel(BaseSentimentModel):
    """
    Weighted ensemble for social media sentiment:
    - BERT (45%): deep contextual understanding
    - VADER (30%): slang, emojis, social text
    - Logistic Regression (25%): TF-IDF classical ML
    """

    name = "ensemble"
    BERT_WEIGHT = 0.45
    VADER_WEIGHT = 0.30
    ML_WEIGHT = 0.25

    def _sklearn_predict(self, text: str) -> tuple[str, float] | None:
        if not (SentimentPredictor.is_available() and TfidfVectorizerService.is_available()):
            return None
        cleaned = preprocess_text(text)
        if not cleaned:
            return None
        try:
            features = TfidfVectorizerService.transform(cleaned)
            return SentimentPredictor.predict(features)
        except Exception:
            return None

    def _combine(self, text: str, bert: SentimentScores | None, vader: SentimentScores) -> SentimentScores:
        ml = self._sklearn_predict(text)

        weights: list[tuple[float, SentimentScores]] = [(self.VADER_WEIGHT, vader)]
        if bert is not None:
            weights.append((self.BERT_WEIGHT, bert))
        if ml is not None:
            ml_label, ml_confidence = ml
            ml_score = LABEL_TO_SCORE.get(ml_label, 0.0) * ml_confidence
            ml_as_scores = SentimentScores(
                positive=ml_confidence if ml_label == "positive" else 0.1,
                negative=ml_confidence if ml_label == "negative" else 0.1,
                neutral=ml_confidence if ml_label == "neutral" else 0.1,
                compound=ml_score,
                label=ml_label,
            )
            weights.append((self.ML_WEIGHT, ml_as_scores))

        total_weight = sum(weight for weight, _ in weights) or 1.0

        compound = sum(w * s.compound for w, s in weights) / total_weight
        positive = sum(w * s.positive for w, s in weights) / total_weight
        negative = sum(w * s.negative for w, s in weights) / total_weight
        neutral = sum(w * s.neutral for w, s in weights) / total_weight

        compound = max(-1.0, min(1.0, compound))
        label = VaderAnalyzer.compound_to_label(compound)

        total = positive + negative + neutral or 1.0
        return SentimentScores(
            positive=round(positive / total, 4),
            negative=round(negative / total, 4),
            neutral=round(neutral / total, 4),
            compound=round(compound, 4),
            label=label,
        )

    def predict(self, text: str) -> SentimentScores:
        vader = VaderSentimentModel().predict(text)
        bert = BertSentimentAnalyzer.analyze(text)
        return self._combine(text, bert, vader)

    def predict_batch(self, texts: list[str]) -> list[SentimentScores]:
        vader_model = VaderSentimentModel()
        vader_scores = [vader_model.predict(text) for text in texts]
        bert_scores = BertSentimentAnalyzer.analyze_batch(texts)

        return [
            self._combine(text, bert, vader)
            for text, bert, vader in zip(texts, bert_scores, vader_scores)
        ]
