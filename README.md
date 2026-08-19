# Sentiment Analysis on Social Media

A full-stack application that collects comments from Reddit and X (Twitter), preprocesses text, performs ML-based sentiment analysis using VADER, and displays interactive visualizations through a modern web dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   React Frontend (Vite)                      │
│   Home (minimal) → Results Dashboard → History               │
│              Recharts │ Dark Mode │ Export                   │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                             │
│  Routes → Services → ML (VADER) → SQLite                      │
│  Reddit RSS feeds (no API keys) │ X API (optional)            │
└─────────────────────────────────────────────────────────────┘
```

## Folder Structure

```
├── frontend/
│   ├── src/
│   │   ├── components/     # UI, charts, dashboard widgets
│   │   ├── pages/          # Home, Results, History, NotFound
│   │   ├── services/       # Axios API client
│   │   ├── context/        # Theme, Toast providers
│   │   └── styles/         # CSS variables, animations
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── routes/         # analyze, reddit, twitter, history, health
│   │   ├── services/       # Analysis, Reddit, Twitter services
│   │   ├── ml/             # VADER, preprocessor, model registry
│   │   ├── schemas/        # Pydantic models
│   │   ├── database/       # SQLAlchemy models
│   │   └── utils/          # Input detection, text processing
│   ├── main.py
│   └── requirements.txt
└── README.md
```

## Requirements

- Python 3.11+
- Node.js 18+
- No Reddit API keys required (uses public RSS feeds)
- Optional: X/Twitter Bearer token

## Installation

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
```

## How to Run

**Terminal 1 — Backend:**

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend:**

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Usage

1. Enter a **keyword** (e.g. `ChatGPT`, `Tesla`, `IPL`) or paste a **Reddit post URL** or **X/Twitter post URL**
2. Click **Analyze**
3. View the interactive dashboard with charts, keyword cloud, and comment tables
4. Export results as CSV, JSON, or text report

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/analyze` | Auto-detect input type, fetch comments, analyze |
| `GET` | `/analyze/{id}` | Get analysis by ID |
| `POST` | `/reddit` | Analyze Reddit post URL |
| `POST` | `/twitter` | Analyze X/Twitter post URL |
| `GET` | `/history` | Paginated analysis history |
| `GET` | `/history/{id}` | Full analysis from history |
| `DELETE` | `/history/{id}` | Delete analysis record |
| `GET` | `/health` | Service health check |

### Example

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"query": "ChatGPT"}'
```

## Machine Learning

- **Primary model:** VADER Sentiment Analyzer
- **Preprocessing:** lowercase, URL/HTML/punctuation/emoji/number removal, tokenization, stopwords, lemmatization
- **Extensible:** Model registry supports adding Naive Bayes, Random Forest, Logistic Regression, SVM

## Reddit Data (RSS + JSON — no API approval)

| Step | Method | Purpose |
|------|--------|---------|
| 1 | **RSS** | Discover posts for keyword search |
| 2 | **JSON** (`post_url/.json`) | Fetch real comment threads |
| 3 | **RSS fallback** | Post titles/bodies if JSON is blocked |

Configure in `backend/.env`:

```env
REDDIT_POST_LIMIT=25          # posts discovered per keyword
REDDIT_COMMENT_FETCH_LIMIT=50 # total items analyzed
```

**Sentiment model:** Weighted **ensemble** for higher accuracy:

| Component | Weight | Role |
|-----------|--------|------|
| **BERT** | 45% | Deep contextual language understanding |
| **VADER** | 30% | Social media slang, emojis, intensity |
| **Logistic Regression** | 25% | TF-IDF classical ML baseline |

Default BERT model: `nlptown/bert-base-multilingual-uncased-sentiment` (1–5 star → sentiment).

First analysis downloads BERT weights (~670MB). Set `BERT_PRELOAD=true` to load at startup.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | SQLite connection string |
| `CORS_ORIGINS` | Allowed frontend origins |
| `REDDIT_USER_AGENT` | User-Agent string for RSS requests |
| `BERT_ENABLED` | Enable BERT in ensemble (default: true) |
| `BERT_MODEL_NAME` | Hugging Face BERT model ID |
| `BERT_PRELOAD` | Load BERT at startup (default: false) |
| `TWITTER_BEARER_TOKEN` | Optional X API token |
| `VITE_API_BASE_URL` | Backend URL for frontend |

## Testing

```bash
cd backend
pytest tests/ -v
```

## Tech Stack

**Frontend:** React, Vite, Recharts, Axios, CSS  
**Backend:** FastAPI, Uvicorn, Pydantic, SQLAlchemy  
**ML:** NLTK, VADER, BERT (Transformers), Scikit-learn, Pandas, NumPy  
**APIs:** Reddit RSS, X/Twitter (optional)
