"""BERT-based sentiment analysis using Hugging Face Transformers."""

import logging
import re

from app.config import get_settings
from app.ml.base_model import BaseSentimentModel, SentimentScores
from app.ml.vader_analyzer import VaderAnalyzer

logger = logging.getLogger(__name__)
settings = get_settings()

STAR_PATTERN = re.compile(r"(\d)\s*star", re.IGNORECASE)
MAX_INPUT_CHARS = 2000


class BertSentimentAnalyzer:
    """Lazy-loaded BERT sentiment pipeline."""

    _pipeline = None
    _load_error: str | None = None

    @classmethod
    def is_available(cls) -> bool:
        if not settings.bert_enabled:
            return False
        if cls._load_error:
            return False
        try:
            import transformers  # noqa: F401
            import torch  # noqa: F401

            return True
        except ImportError:
            return False

    @classmethod
    def load(cls):
        if cls._pipeline is not None:
            return cls._pipeline
        if cls._load_error:
            raise RuntimeError(cls._load_error)

        try:
            from transformers import pipeline

            logger.info("Loading BERT model: %s (first run may download weights)...", settings.bert_model_name)
            cls._pipeline = pipeline(
                "text-classification",
                model=settings.bert_model_name,
                tokenizer=settings.bert_model_name,
                device=settings.bert_device,
                truncation=True,
                max_length=settings.bert_max_length,
            )
            logger.info("BERT model loaded successfully.")
            return cls._pipeline
        except Exception as exc:
            cls._load_error = str(exc)
            logger.error("Failed to load BERT model: %s", exc)
            raise

    @classmethod
    def reset(cls) -> None:
        cls._pipeline = None
        cls._load_error = None

    @staticmethod
    def _prepare_text(text: str) -> str:
        cleaned = text.strip()
        if not cleaned:
            return ""
        return cleaned[:MAX_INPUT_CHARS]

    @classmethod
    def _parse_star_result(cls, label: str, confidence: float) -> SentimentScores:
        match = STAR_PATTERN.search(label)
        stars = int(match.group(1)) if match else 3
        stars = max(1, min(5, stars))

        compound = round(((stars - 3) / 2.0) * max(confidence, 0.5), 4)
        compound = max(-1.0, min(1.0, compound))

        if stars <= 2:
            negative = 0.55 + 0.35 * confidence
            positive = max(0.05, 0.25 - confidence * 0.15)
            neutral = max(0.05, 1.0 - positive - negative)
            sentiment = "negative"
        elif stars == 3:
            neutral = 0.55 + 0.30 * confidence
            positive = 0.225
            negative = max(0.05, 1.0 - neutral - positive)
            sentiment = "neutral"
        else:
            positive = 0.55 + 0.35 * confidence
            negative = max(0.05, 0.25 - confidence * 0.15)
            neutral = max(0.05, 1.0 - positive - negative)
            sentiment = "positive"

        total = positive + negative + neutral
        return SentimentScores(
            positive=round(positive / total, 4),
            negative=round(negative / total, 4),
            neutral=round(neutral / total, 4),
            compound=compound,
            label=sentiment,
        )

    @classmethod
    def _parse_binary_result(cls, label: str, confidence: float) -> SentimentScores:
        normalized = label.upper()
        if "POS" in normalized:
            compound = round(0.5 + 0.5 * confidence, 4)
            return SentimentScores(
                positive=round(confidence, 4),
                negative=round(max(0.0, 1.0 - confidence - 0.05), 4),
                neutral=0.05,
                compound=compound,
                label="positive",
            )
        compound = round(-0.5 - 0.5 * confidence, 4)
        return SentimentScores(
            positive=0.05,
            negative=round(confidence, 4),
            neutral=round(max(0.0, 1.0 - confidence - 0.05), 4),
            compound=compound,
            label="negative",
        )

    @classmethod
    def _result_to_scores(cls, result: dict) -> SentimentScores:
        label = str(result.get("label", ""))
        confidence = float(result.get("score", 0.5))

        if STAR_PATTERN.search(label):
            return cls._parse_star_result(label, confidence)

        if label.upper() in {"NEGATIVE", "NEUTRAL", "POSITIVE", "LABEL_0", "LABEL_1", "LABEL_2"}:
            if "NEU" in label.upper():
                return SentimentScores(0.15, 0.15, 0.70, 0.0, "neutral")
            if "POS" in label.upper() or label.endswith("1") or label.endswith("2"):
                return cls._parse_binary_result("POSITIVE", confidence)
            return cls._parse_binary_result("NEGATIVE", confidence)

        return cls._parse_star_result(label, confidence)

    @classmethod
    def analyze(cls, text: str) -> SentimentScores | None:
        prepared = cls._prepare_text(text)
        if not prepared or not cls.is_available():
            return None

        try:
            pipe = cls.load()
            results = pipe(prepared)
            if isinstance(results, dict):
                results = [results]
            if not results:
                return None
            return cls._result_to_scores(results[0])
        except Exception as exc:
            logger.warning("BERT inference failed: %s", exc)
            return None

    @classmethod
    def analyze_batch(cls, texts: list[str]) -> list[SentimentScores | None]:
        prepared = [cls._prepare_text(text) for text in texts]
        valid_indices = [i for i, text in enumerate(prepared) if text]

        if not valid_indices or not cls.is_available():
            return [None] * len(texts)

        outputs: list[SentimentScores | None] = [None] * len(texts)

        try:
            pipe = cls.load()
            batch_input = [prepared[i] for i in valid_indices]
            batch_results = pipe(batch_input)

            for idx, result in zip(valid_indices, batch_results):
                if isinstance(result, list) and result:
                    outputs[idx] = cls._result_to_scores(result[0])
                elif isinstance(result, dict):
                    outputs[idx] = cls._result_to_scores(result)
        except Exception as exc:
            logger.warning("BERT batch inference failed, falling back to single: %s", exc)
            for i in valid_indices:
                outputs[i] = cls.analyze(texts[i])

        return outputs


class BertSentimentModel(BaseSentimentModel):
    """BERT implementation of BaseSentimentModel."""

    name = "bert"

    def predict(self, text: str) -> SentimentScores:
        scores = BertSentimentAnalyzer.analyze(text)
        if scores is not None:
            return scores

        from app.ml.vader_analyzer import VaderSentimentModel

        return VaderSentimentModel().predict(text)

    def predict_batch(self, texts: list[str]) -> list[SentimentScores]:
        bert_scores = BertSentimentAnalyzer.analyze_batch(texts)
        from app.ml.vader_analyzer import VaderSentimentModel

        vader_model = VaderSentimentModel()
        results: list[SentimentScores] = []

        for text, bert in zip(texts, bert_scores):
            if bert is not None:
                results.append(bert)
            else:
                results.append(vader_model.predict(text))

        return results
