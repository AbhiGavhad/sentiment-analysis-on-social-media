#!/usr/bin/env bash
# Start backend + frontend development servers
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

cleanup() {
  echo ""
  echo "==> Shutting down servers..."
  [ -n "${BACKEND_PID:-}" ] && kill "$BACKEND_PID" 2>/dev/null || true
  [ -n "${FRONTEND_PID:-}" ] && kill "$FRONTEND_PID" 2>/dev/null || true
  wait 2>/dev/null || true
  echo "    Done."
}
trap cleanup EXIT INT TERM

echo "==> Starting Sentiment Analysis (dev mode)"

# Backend
cd "$BACKEND"
if [ ! -d "venv" ]; then
  echo "ERROR: Virtual environment not found. Run ./scripts/setup.sh first."
  exit 1
fi

# shellcheck disable=SC1091
source venv/bin/activate
echo "    Backend  → http://localhost:8000  (docs: /docs)"
uvicorn main:app --host 127.0.0.1 --port 8000 --reload &
BACKEND_PID=$!

sleep 2

# Frontend
cd "$FRONTEND"
if ! command -v npm >/dev/null 2>&1; then
  echo "WARNING: npm not found — backend running alone at http://localhost:8000"
  wait "$BACKEND_PID"
  exit 0
fi

if [ ! -d "node_modules" ]; then
  echo "    Installing frontend dependencies..."
  npm install
fi

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

echo "    Frontend → http://localhost:5173"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "==> Both servers running. Press Ctrl+C to stop."
wait
