"""Abstract base for pluggable sentiment analysis models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SentimentScores:
    positive: float
    negative: float
    neutral: float
    compound: float
    label: str


class BaseSentimentModel(ABC):
    """Interface for sentiment classifiers (VADER, Naive Bayes, SVM, etc.)."""

    name: str = "base"

    @abstractmethod
    def predict(self, text: str) -> SentimentScores:
        """Return sentiment scores and predicted label for raw text."""
