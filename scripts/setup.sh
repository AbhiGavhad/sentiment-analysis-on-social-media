#!/usr/bin/env bash
# First-time project setup (backend venv, deps, ML model training)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

echo "==> Setting up Sentiment Analysis project"
echo "    Root: $ROOT"

# Backend
echo ""
echo "==> Backend setup"
cd "$BACKEND"

if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo "    Created Python virtual environment"
fi

# shellcheck disable=SC1091
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "    Python dependencies installed"

mkdir -p data app/ml/models

if [ ! -f "app/ml/models/sentiment_model.pkl" ]; then
  echo "    Training ML model from sample dataset..."
  python -m app.ml.train_model --data data/sample_dataset.csv
else
  echo "    ML model already exists — skipping training"
fi

# Frontend
echo ""
echo "==> Frontend setup"
cd "$FRONTEND"

if command -v npm >/dev/null 2>&1; then
  npm install
  if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "    Created frontend/.env"
  fi
  echo "    Node dependencies installed"
else
  echo "    WARNING: npm not found — install Node.js 18+ and run: cd frontend && npm install"
fi

# Root env
cd "$ROOT"
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "    Created root .env"
fi

echo ""
echo "==> Setup complete!"
echo ""
echo "Start development servers:"
echo "  ./scripts/start-dev.sh"
echo ""
echo "Or with Docker:"
echo "  docker compose up --build"
