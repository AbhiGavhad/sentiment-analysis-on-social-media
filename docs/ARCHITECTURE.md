# System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                   React Frontend (Vite)                          │
│   Home (minimal) → Results Dashboard → History                   │
│              Recharts │ Dark Mode │ Export CSV/JSON              │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST (JSON)
┌────────────────────────────▼────────────────────────────────────┐
│                     FastAPI Backend (Python)                     │
│  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Routes  │→ │ Services │→ │ ML Layer │→ │ SQLite Database  │  │
│  │         │  │          │  │ VADER    │  │ analysis_sessions│  │
│  └─────────┘  └──────────┘  │ Registry │  └──────────────────┘  │
│                              └──────────┘                        │
└─────────────────────────────────────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        Reddit RSS feeds     X/Twitter API
        (no API keys)        (optional)
```

## Application Flow

1. User enters keyword, Reddit URL, or X URL on the minimal home page
2. `POST /analyze` auto-detects input type via `input_detector.py`
3. Comments are fetched from Reddit (search or post) or X
4. Each comment runs through preprocessing + VADER sentiment analysis
5. Aggregated stats, charts data, and keywords are returned
6. Frontend redirects to `/results/{id}` with full dashboard

## Backend Layers

| Layer | Path | Role |
|-------|------|------|
| Routes | `app/routes/` | HTTP controllers |
| Services | `app/services/` | Business logic, API fetching |
| ML | `app/ml/` | VADER, preprocessor, model registry |
| Schemas | `app/schemas/` | Pydantic request/response models |
| Database | `app/database/` | SQLAlchemy ORM |

## ML Pipeline

```
Raw Comment
    → preprocess (lowercase, URLs, HTML, emoji, numbers, lemmatize)
    → VADER Sentiment Analyzer (primary)
    → CommentSentiment (pos/neg/neu/compound/label)
    → Aggregate summary + keywords + distributions
```

Future models (Naive Bayes, Random Forest, LR, SVM) plug into `ModelRegistry`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/analyze` | Unified analysis entry point |
| POST | `/reddit` | Reddit post URL analysis |
| POST | `/twitter` | X/Twitter post URL analysis |
| GET | `/history` | Paginated analysis history |
| GET | `/health` | Health check |

## Frontend Routes

| Path | Page | Description |
|------|------|-------------|
| `/` | Home | Title + search + analyze only |
| `/results/:id` | Results | Full dashboard with charts |
| `/history` | History | Past analyses |
| `*` | NotFound | 404 page |
