# Deployment Guide

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.10+ |
| Node.js | 18+ |
| npm | 9+ |
| Docker (optional) | 24+ |
| Docker Compose (optional) | 2+ |

---

## Option A — Local Development (Recommended for viva prep)

### 1. One-time setup

```bash
chmod +x scripts/*.sh
make setup
# or: ./scripts/setup.sh
```

This will:
- Create Python virtual environment
- Install backend dependencies
- Train the ML model from `backend/data/sample_dataset.csv`
- Install frontend dependencies (if npm is available)

### 2. Start both servers

```bash
make dev
# or: ./scripts/start-dev.sh
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |

### 3. Seed demo data (optional)

```bash
make seed
# or: ./scripts/seed-demo.sh
```

---

## Option B — Docker Compose (Production-like)

```bash
docker compose up --build -d
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |

**Persistent volumes:**
- `sentiment-db` — SQLite database
- `sentiment-models` — trained `.pkl` model files

Stop containers:

```bash
docker compose down
```

Remove volumes (reset all data):

```bash
docker compose down -v
```

---

## Option C — Manual Production Build

### Backend

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
python -m app.ml.train_model --data data/sample_dataset.csv
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run build
# Serve dist/ with any static server (nginx, serve, etc.)
npx serve -s dist -l 5173
```

Set `VITE_API_BASE_URL` to your backend URL before building:

```bash
VITE_API_BASE_URL=https://api.yourdomain.com npm run build
```

---

## Environment Variables

Copy `.env.example` to `.env` at project root and `frontend/.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./data/sentiment.db` | SQLite connection |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed frontend origins |
| `ML_MODEL_PATH` | `app/ml/models/sentiment_model.pkl` | Classifier pickle |
| `ML_VECTORIZER_PATH` | `app/ml/models/tfidf_vectorizer.pkl` | TF-IDF pickle |
| `VADER_ENABLED` | `true` | Enable VADER scoring |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Frontend API base URL |

---

## Retraining the Model

Use your own labeled CSV with columns `text` and `sentiment`:

```bash
cd backend
source venv/bin/activate
python -m app.ml.train_model --data path/to/your_dataset.csv
```

Labels must be: `positive`, `negative`, or `neutral`.

---

## Testing

### Automated integration tests (pytest)

```bash
make test
# or:
cd backend && source venv/bin/activate
pip install -r requirements-dev.txt
pytest tests/ -v
```

### Live API smoke tests (backend must be running)

```bash
make e2e
# or: ./scripts/e2e-test.sh
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| CORS errors in browser | Add your frontend URL to `CORS_ORIGINS` in backend `.env` |
| NLTK download fails | App auto-falls back to built-in preprocessing |
| Model not found | Run `python -m app.ml.train_model --data data/sample_dataset.csv` |
| npm not found | Install Node.js from https://nodejs.org |
| Port already in use | Change ports in `vite.config.js` or uvicorn `--port` |
