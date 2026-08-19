"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Sentiment Analysis API"
    app_version: str = "1.0.0"
    debug: bool = False

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    database_url: str = "sqlite:///./data/sentiment.db"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    ml_model_path: str = "app/ml/models/sentiment_model.pkl"
    ml_vectorizer_path: str = "app/ml/models/tfidf_vectorizer.pkl"
    vader_enabled: bool = True

    bert_enabled: bool = True
    bert_model_name: str = "nlptown/bert-base-multilingual-uncased-sentiment"
    bert_max_length: int = 256
    bert_device: int = -1
    bert_preload: bool = False

    reddit_user_agent: str = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    )
    reddit_post_limit: int = 25
    reddit_comment_fetch_limit: int = 25
    reddit_rss_fetch_limit: int = 25
    reddit_rss_max_retries: int = 5
    reddit_request_interval_seconds: float = 2.0
    reddit_rss_cache_enabled: bool = True
    reddit_rss_cache_ttl_seconds: int = 600

    twitter_bearer_token: str | None = None

    @property
    def resolved_model_path(self) -> Path:
        path = Path(self.ml_model_path)
        return path if path.is_absolute() else self.base_dir / path

    @property
    def resolved_vectorizer_path(self) -> Path:
        path = Path(self.ml_vectorizer_path)
        return path if path.is_absolute() else self.base_dir / path

    @property
    def resolved_database_path(self) -> Path | None:
        if not self.database_url.startswith("sqlite"):
            return None
        raw = self.database_url.removeprefix("sqlite:///")
        db_path = Path(raw)
        return db_path if db_path.is_absolute() else self.base_dir / db_path

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
