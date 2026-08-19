"""Pytest configuration — set test environment before app imports."""

import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

TEST_DIR = Path(tempfile.mkdtemp(prefix="sentiment_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DIR / 'test.db'}"
os.environ["CORS_ORIGINS"] = "http://testserver"
os.environ["VADER_ENABLED"] = "true"
os.environ["BERT_ENABLED"] = "false"
os.environ["BERT_PRELOAD"] = "false"

from main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    """TestClient that triggers FastAPI startup (DB init + ML bootstrap)."""
    with TestClient(app) as test_client:
        yield test_client
