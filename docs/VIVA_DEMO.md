# Viva / Demo Script

Use this checklist during your final year project presentation.

---

## Pre-Demo Setup (5 minutes before)

```bash
# Terminal 1
make setup    # first time only
make dev      # starts backend + frontend

# Terminal 2 (optional — populate charts)
make seed
```

Verify:
- [ ] http://localhost:5173 loads Home page
- [ ] http://localhost:8000/docs shows Swagger UI
- [ ] Dark mode toggle works

---

## Demo Flow (10–15 minutes)

### 1. Introduction (1 min)

> "This is a full-stack Sentiment Analysis system for social media text. It uses TF-IDF + Logistic Regression with VADER enrichment, built with FastAPI and React."

Open **Home** page — point out ML pipeline workflow steps.

---

### 2. Live Sentiment Analysis (3 min)

Navigate to **Live Analysis**.

**Custom Text demo:**
1. Click a sample text chip OR type: *"I love this AI project, it's amazing!"*
2. Click **Analyze Sentiment**
3. Show result: emoji, prediction, confidence, VADER score, processing time

**Reddit RSS demo:**
1. Switch to **Reddit RSS** tab
2. URL: `https://www.reddit.com/r/MachineLearning/.rss`
3. Click **Analyze Sentiment**
4. Show batch results from real posts

---

### 3. Dashboard (2 min)

Navigate to **Dashboard**.

Highlight:
- Total posts, positive/negative/neutral counts
- Model accuracy and avg processing time
- **Pie chart** — sentiment distribution
- **Line chart** — daily sentiment trend
- **Recent analyses** list

> "Dashboard auto-refreshes after every prediction."

---

### 4. History (2 min)

Navigate to **History**.

Demonstrate:
- Search by keyword
- Filter by sentiment (Positive / Negative / Neutral)
- Filter by source (Reddit / Custom Text)
- Pagination
- Delete a record

---

### 5. About Page (2 min)

Navigate to **About**.

Explain:
- ML workflow pipeline diagram
- TF-IDF vectorization
- Logistic Regression classifier
- VADER for social media text
- Live model accuracy from API

---

### 6. API Documentation (1 min)

Open http://localhost:8000/docs

Show:
- REST endpoints list
- Try **POST /predict** from Swagger
- JSON request/response structure

---

### 7. Architecture Overview (2 min)

Explain layered architecture:

```
React (UI) → Axios API → FastAPI Routes → Services → ML Pipeline → SQLite
```

Mention:
- Modular backend folders: routes, services, ml, schemas, database
- Pickle model storage
- SQLite persistence

---

## Expected Q&A

| Question | Answer |
|----------|--------|
| Why TF-IDF? | Converts text to numerical features; weights important terms |
| Why Logistic Regression? | Fast, interpretable, works well with sparse TF-IDF vectors |
| Why VADER? | Optimized for social media — handles emojis, slang, caps |
| How is confidence calculated? | `predict_proba` max probability from Logistic Regression |
| What dataset did you use? | Sample social media CSV; can be replaced with Sentiment140 etc. |
| How to improve accuracy? | Larger labeled dataset, hyperparameter tuning, ensemble models |
| Why SQLite? | Lightweight, zero-config, ideal for academic projects |
| How does Reddit integration work? | RSS feed parsed with feedparser, each post analyzed individually |

---

## Backup Plan

If live Reddit fetch fails (network/firewall):
- Use **Custom Text** tab only
- Run `make seed` beforehand to populate dashboard charts
- Show Swagger UI for API demo

---

## Quick Commands Reference

```bash
make setup      # First-time install
make dev        # Start dev servers
make seed       # Populate demo data
make test       # Run pytest integration tests
make e2e        # Run curl smoke tests
make docker-up  # Docker deployment
```
