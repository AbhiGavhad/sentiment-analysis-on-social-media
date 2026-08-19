"""Bootstrap ML artifacts on first startup if missing."""

import logging
from pathlib import Path

from app.config import get_settings
from app.ml.bert_analyzer import BertSentimentAnalyzer
from app.ml.predictor import SentimentPredictor
from app.ml.train_model import train
from app.ml.vectorizer import TfidfVectorizerService

logger = logging.getLogger(__name__)
settings = get_settings()


def ensure_model_artifacts() -> None:
    """Train default model from sample dataset if pickle files are missing."""
    if SentimentPredictor.is_available() and TfidfVectorizerService.is_available():
        logger.info("ML model artifacts found — skipping bootstrap training.")
        return

    sample_data = settings.base_dir / "data" / "sample_dataset.csv"
    if not sample_data.exists():
        logger.warning("Sample dataset not found at %s — sklearn model optional.", sample_data)
        return

    logger.info("ML artifacts missing — training default model from sample dataset...")
    output_dir = settings.resolved_model_path.parent
    train(sample_data, output_dir)
    logger.info("Default model training complete.")


def preload_models() -> None:
    """Load model registry and optional sklearn/BERT artifacts."""
    from app.ml.model_registry import init_model_registry

    init_model_registry()

    if SentimentPredictor.is_available() and TfidfVectorizerService.is_available():
        SentimentPredictor.load()
        TfidfVectorizerService.load()
        logger.info("Sklearn TF-IDF + Logistic Regression loaded.")

    if settings.bert_enabled and settings.bert_preload and BertSentimentAnalyzer.is_available():
        try:
            BertSentimentAnalyzer.load()
            logger.info("BERT model preloaded.")
        except Exception as exc:
            logger.warning("BERT preload skipped: %s", exc)
    elif settings.bert_enabled and BertSentimentAnalyzer.is_available():
        logger.info("BERT enabled — loads on first analysis request.")
    else:
        logger.info("BERT disabled or transformers not installed — using VADER + sklearn ensemble.")
