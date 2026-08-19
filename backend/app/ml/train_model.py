"""
Offline model training script.

Usage:
    cd backend
    python -m app.ml.train_model --data data/sample_dataset.csv

Trains Logistic Regression on TF-IDF features and saves pickle files.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from app.config import get_settings
from app.database.connection import SessionLocal, init_db
from app.database.models import ModelMetadata
from app.ml.predictor import SENTIMENT_TO_LABEL, SentimentPredictor
from app.ml.preprocessor import preprocess_text
from app.ml.vectorizer import TfidfVectorizerService

settings = get_settings()

LABEL_COLUMN_CANDIDATES = ("sentiment", "label", "target", "class")


def _resolve_label_column(df: pd.DataFrame) -> str:
    for col in LABEL_COLUMN_CANDIDATES:
        if col in df.columns:
            return col
    raise ValueError(f"CSV must contain a label column: one of {LABEL_COLUMN_CANDIDATES}")


def _resolve_text_column(df: pd.DataFrame) -> str:
    for col in ("text", "tweet", "content", "message", "review"):
        if col in df.columns:
            return col
    raise ValueError("CSV must contain a text column (text, tweet, content, message, or review)")


def _encode_labels(labels: pd.Series) -> pd.Series:
    mapped = labels.astype(str).str.strip().str.lower()
    unknown = set(mapped.unique()) - set(SENTIMENT_TO_LABEL.keys())
    if unknown:
        raise ValueError(f"Unknown sentiment labels: {unknown}. Use positive, negative, neutral.")
    return mapped.map(SENTIMENT_TO_LABEL)


def train(data_path: Path, output_dir: Path | None = None) -> dict:
    """Train sentiment classifier and save model artifacts."""
    output_dir = output_dir or settings.resolved_model_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path)
    text_col = _resolve_text_column(df)
    label_col = _resolve_label_column(df)

    df = df[[text_col, label_col]].dropna()
    df[text_col] = df[text_col].astype(str)

    print(f"Loaded {len(df)} samples from {data_path}")
    print("Preprocessing text...")
    df["clean_text"] = df[text_col].apply(preprocess_text)
    df = df[df["clean_text"].str.len() > 0]

    y = _encode_labels(df[label_col])
    X_text = df["clean_text"]

    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True,
    )
    X = vectorizer.fit_transform(X_text)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = LogisticRegression(
        max_iter=1000,
        solver="lbfgs",
        class_weight="balanced",
        random_state=42,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    accuracy = float(accuracy_score(y_test, y_pred))

    model_path = output_dir / "sentiment_model.pkl"
    vectorizer_path = output_dir / "tfidf_vectorizer.pkl"

    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)

    SentimentPredictor.reset()
    TfidfVectorizerService.reset()

    print(f"\nAccuracy: {accuracy:.4f}")
    print(classification_report(y_test, y_pred, target_names=["negative", "neutral", "positive"]))
    print(f"Model saved to {model_path}")
    print(f"Vectorizer saved to {vectorizer_path}")

    _save_metadata(accuracy, data_path.name, vectorizer.max_features)

    return {
        "accuracy": accuracy,
        "model_path": str(model_path),
        "vectorizer_path": str(vectorizer_path),
        "samples": len(df),
    }


def _save_metadata(accuracy: float, dataset_name: str, feature_count: int) -> None:
    init_db()
    db = SessionLocal()
    try:
        db.query(ModelMetadata).delete()
        db.add(
            ModelMetadata(
                model_name="sentiment_lr_v1",
                algorithm="Logistic Regression",
                accuracy=accuracy,
                trained_at=datetime.utcnow(),
                dataset_name=dataset_name,
                feature_count=feature_count,
                notes="TF-IDF + Logistic Regression trained via train_model.py",
            )
        )
        db.commit()
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Train sentiment analysis model")
    parser.add_argument("--data", type=Path, required=True, help="Path to training CSV")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output directory for pickle files (default: app/ml/models)",
    )
    args = parser.parse_args()
    train(args.data, args.output)


if __name__ == "__main__":
    main()
