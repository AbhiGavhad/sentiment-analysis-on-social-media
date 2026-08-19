# REST API Endpoints

**Base URL:** `http://localhost:8000`  
**Format:** JSON  
**Docs:** `/docs` (Swagger UI), `/redoc` (ReDoc)

---

## Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check & API info |
| GET | `/dashboard` | Dashboard statistics & recent analyses |
| POST | `/predict` | Analyze custom text sentiment |
| POST | `/reddit` | Fetch Reddit RSS & analyze posts |
| GET | `/history` | Paginated prediction history |
| DELETE | `/history/{id}` | Delete a prediction record |
| GET | `/analytics` | Chart data for visualizations |
| GET | `/model-info` | ML model metadata |
| POST | `/contact` | Submit contact form *(bonus)* |

---

## GET `/`

Health check and API metadata.

**Response 200:**
```json
{
  "status": "ok",
  "message": "Sentiment Analysis API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

---

## GET `/dashboard`

Returns aggregate stats and recent predictions for the dashboard page.

**Response 200:**
```json
{
  "total_posts": 1250,
  "positive_count": 520,
  "negative_count": 380,
  "neutral_count": 350,
  "accuracy": 0.87,
  "avg_processing_time_ms": 45.2,
  "recent_analyses": [
    {
      "id": 1249,
      "source": "reddit",
      "input_text": "This product is amazing!",
      "prediction": "positive",
      "confidence": 0.94,
      "created_at": "2026-06-27T10:30:00"
    }
  ]
}
```

---

## POST `/predict`

Analyze sentiment of custom text input.

**Request Body:**
```json
{
  "text": "I love this new AI project!",
  "source": "custom_text"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | yes | Text to analyze (min 1 char) |
| `source` | string | no | Default: `custom_text` |

**Response 200:**
```json
{
  "id": 1250,
  "source": "custom_text",
  "input_text": "I love this new AI project!",
  "prediction": "positive",
  "confidence": 0.91,
  "vader_compound": 0.68,
  "emoji": "😊",
  "processing_time_ms": 38.5,
  "created_at": "2026-06-27T10:35:00"
}
```

**Response 422:** Validation error (empty text)

---

## POST `/reddit`

Fetch posts from a Reddit RSS feed URL and analyze each post.

**Request Body:**
```json
{
  "rss_url": "https://www.reddit.com/r/MachineLearning/.rss",
  "limit": 10
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `rss_url` | string | yes | Valid Reddit RSS URL |
| `limit` | integer | no | Max posts to fetch (default: 10, max: 50) |

**Response 200:**
```json
{
  "rss_url": "https://www.reddit.com/r/MachineLearning/.rss",
  "posts_analyzed": 10,
  "results": [
    {
      "id": 1251,
      "source": "reddit",
      "input_text": "New paper on transformers...",
      "prediction": "neutral",
      "confidence": 0.72,
      "vader_compound": 0.05,
      "emoji": "😐",
      "processing_time_ms": 42.1,
      "created_at": "2026-06-27T10:36:00"
    }
  ]
}
```

**Response 400:** Invalid RSS URL or fetch failure

---

## GET `/history`

Retrieve paginated prediction history with search and filter.

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `page_size` | int | 10 | Items per page (max 100) |
| `search` | string | — | Search in `input_text` |
| `prediction` | string | — | Filter: `positive`, `negative`, `neutral` |
| `source` | string | — | Filter: `reddit`, `custom_text`, `twitter` |
| `sort_by` | string | `created_at` | Sort field |
| `sort_order` | string | `desc` | `asc` or `desc` |

**Response 200:**
```json
{
  "items": [
    {
      "id": 1250,
      "source": "custom_text",
      "input_text": "I love this new AI project!",
      "prediction": "positive",
      "confidence": 0.91,
      "vader_compound": 0.68,
      "processing_time_ms": 38.5,
      "created_at": "2026-06-27T10:35:00"
    }
  ],
  "total": 1250,
  "page": 1,
  "page_size": 10,
  "total_pages": 125
}
```

---

## DELETE `/history/{id}`

Delete a single prediction record.

**Path Parameters:**
- `id` (integer) — Prediction record ID

**Response 200:**
```json
{
  "message": "Prediction deleted successfully",
  "id": 1250
}
```

**Response 404:** Record not found

---

## GET `/analytics`

Returns aggregated data for Recharts visualizations.

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `days` | int | 30 | Days of trend data |

**Response 200:**
```json
{
  "sentiment_distribution": [
    { "name": "Positive", "value": 520, "color": "#22c55e" },
    { "name": "Negative", "value": 380, "color": "#ef4444" },
    { "name": "Neutral",  "value": 350, "color": "#6b7280" }
  ],
  "source_breakdown": [
    { "source": "reddit", "positive": 200, "negative": 150, "neutral": 100 },
    { "source": "custom_text", "positive": 320, "negative": 230, "neutral": 250 }
  ],
  "daily_trend": [
    { "date": "2026-06-25", "positive": 45, "negative": 30, "neutral": 25 },
    { "date": "2026-06-26", "positive": 52, "negative": 28, "neutral": 30 }
  ],
  "confidence_distribution": [
    { "range": "0.0-0.2", "count": 10 },
    { "range": "0.2-0.4", "count": 45 },
    { "range": "0.4-0.6", "count": 120 },
    { "range": "0.6-0.8", "count": 380 },
    { "range": "0.8-1.0", "count": 695 }
  ]
}
```

---

## GET `/model-info`

Returns ML model metadata for the About page.

**Response 200:**
```json
{
  "model_name": "sentiment_lr_v1",
  "algorithm": "Logistic Regression",
  "vectorizer": "TF-IDF",
  "accuracy": 0.87,
  "feature_count": 5000,
  "trained_at": "2026-06-01T12:00:00",
  "dataset_name": "Social Media Sentiment Dataset",
  "preprocessing_steps": [
    "lowercase",
    "remove_urls",
    "remove_html",
    "remove_punctuation",
    "tokenization",
    "stopword_removal",
    "lemmatization"
  ],
  "vader_enabled": true
}
```

---

## POST `/contact`

Submit contact form (stored in SQLite).

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "Project Inquiry",
  "message": "I have a question about your sentiment analysis model."
}
```

**Response 200:**
```json
{
  "message": "Thank you! Your message has been received.",
  "id": 1
}
```

**Response 422:** Validation error

---

## Error Response Format

All errors follow a consistent structure:

```json
{
  "detail": "Human-readable error message"
}
```

| Status | Meaning |
|--------|---------|
| 400 | Bad request (invalid input, RSS fetch failed) |
| 404 | Resource not found |
| 422 | Validation error (Pydantic) |
| 500 | Internal server error |
