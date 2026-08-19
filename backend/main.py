"""FastAPI application entry point."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database.connection import init_db
from app.ml.bootstrap import ensure_model_artifacts, preload_models
from app.routes import (
    analyze,
    health,
    history,
    reddit_analyze,
    root,
    twitter_analyze,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="REST API for social media sentiment analysis using Machine Learning.",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    ensure_model_artifacts()
    preload_models()
    logger.info("Application startup complete.")


app.include_router(root.router)
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(analyze.router, prefix="/analyze", tags=["Analysis"])
app.include_router(reddit_analyze.router, prefix="/reddit", tags=["Reddit"])
app.include_router(twitter_analyze.router, prefix="/twitter", tags=["Twitter"])
app.include_router(history.router, prefix="/history", tags=["History"])
