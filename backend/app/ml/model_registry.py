"""Registry for sentiment models — ensemble primary with BERT, VADER, sklearn."""

from app.ml.base_model import BaseSentimentModel, SentimentScores
from app.ml.bert_analyzer import BertSentimentModel
from app.ml.ensemble_model import EnsembleSentimentModel
from app.ml.vader_analyzer import VaderSentimentModel


class ModelRegistry:
    """Central access point for sentiment models."""

    _models: dict[str, BaseSentimentModel] = {}
    _primary: str = "ensemble"

    @classmethod
    def register(cls, model: BaseSentimentModel) -> None:
        cls._models[model.name] = model

    @classmethod
    def get(cls, name: str) -> BaseSentimentModel:
        if name not in cls._models:
            raise KeyError(f"Model '{name}' is not registered")
        return cls._models[name]

    @classmethod
    def primary(cls) -> BaseSentimentModel:
        return cls.get(cls._primary)

    @classmethod
    def predict(cls, text: str, model_name: str | None = None) -> SentimentScores:
        model = cls.get(model_name) if model_name else cls.primary()
        return model.predict(text)

    @classmethod
    def predict_batch(cls, texts: list[str], model_name: str | None = None) -> list[SentimentScores]:
        model = cls.get(model_name) if model_name else cls.primary()
        if hasattr(model, "predict_batch"):
            return model.predict_batch(texts)
        return [model.predict(text) for text in texts]

    @classmethod
    def available_models(cls) -> list[str]:
        return list(cls._models.keys())


def init_model_registry() -> None:
    ModelRegistry.register(VaderSentimentModel())
    ModelRegistry.register(BertSentimentModel())
    ModelRegistry.register(EnsembleSentimentModel())
