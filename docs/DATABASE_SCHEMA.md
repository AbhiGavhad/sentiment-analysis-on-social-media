# Database Schema

**Engine:** SQLite  
**ORM:** SQLAlchemy  
**File:** `backend/data/sentiment.db`

---

## Entity Relationship Diagram

```
┌─────────────────────┐       ┌─────────────────────┐
│    predictions      │       │      contacts       │
├─────────────────────┤       ├─────────────────────┤
│ id (PK)             │       │ id (PK)             │
│ source              │       │ name                │
│ input_text          │       │ email               │
│ prediction          │       │ subject             │
│ confidence          │       │ message             │
│ vader_compound      │       │ created_at          │
│ processing_time_ms  │       └─────────────────────┘
│ created_at          │
└─────────────────────┘

┌─────────────────────┐
│   model_metadata    │
├─────────────────────┤
│ id (PK)             │
│ model_name          │
│ algorithm           │
│ accuracy            │
│ trained_at          │
│ dataset_name        │
│ feature_count       │
│ notes               │
└─────────────────────┘
```

---

## Table: `predictions`

Stores every sentiment analysis result.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique record ID |
| `source` | VARCHAR(50) | NOT NULL | `reddit`, `twitter`, `custom_text` |
| `input_text` | TEXT | NOT NULL | Original text analyzed |
| `prediction` | VARCHAR(20) | NOT NULL | `positive`, `negative`, `neutral` |
| `confidence` | FLOAT | NOT NULL | Model confidence (0.0 – 1.0) |
| `vader_compound` | FLOAT | NULL | VADER compound score (-1.0 – 1.0) |
| `processing_time_ms` | FLOAT | NOT NULL | Inference duration in milliseconds |
| `created_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | UTC timestamp |

**Indexes:**
- `idx_predictions_created_at` ON (`created_at`)
- `idx_predictions_prediction` ON (`prediction`)
- `idx_predictions_source` ON (`source`)

---

## Table: `contacts`

Stores contact form submissions.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique record ID |
| `name` | VARCHAR(100) | NOT NULL | Sender name |
| `email` | VARCHAR(255) | NOT NULL | Sender email |
| `subject` | VARCHAR(200) | NOT NULL | Message subject |
| `message` | TEXT | NOT NULL | Message body |
| `created_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Submission timestamp |

---

## Table: `model_metadata`

Tracks ML model training information for the About/Dashboard pages.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique record ID |
| `model_name` | VARCHAR(100) | NOT NULL | e.g. `sentiment_lr_v1` |
| `algorithm` | VARCHAR(100) | NOT NULL | e.g. `Logistic Regression` |
| `accuracy` | FLOAT | NOT NULL | Test set accuracy (0.0 – 1.0) |
| `trained_at` | DATETIME | NOT NULL | Training completion time |
| `dataset_name` | VARCHAR(200) | NULL | Training dataset identifier |
| `feature_count` | INTEGER | NULL | TF-IDF feature dimensions |
| `notes` | TEXT | NULL | Additional model notes |

---

## SQL Reference

See `backend/app/database/schema.sql` for executable DDL.

---

## Sample Queries

### Dashboard aggregates

```sql
SELECT
  COUNT(*) AS total_posts,
  SUM(CASE WHEN prediction = 'positive' THEN 1 ELSE 0 END) AS positive_count,
  SUM(CASE WHEN prediction = 'negative' THEN 1 ELSE 0 END) AS negative_count,
  SUM(CASE WHEN prediction = 'neutral'  THEN 1 ELSE 0 END) AS neutral_count,
  AVG(processing_time_ms) AS avg_processing_time_ms
FROM predictions;
```

### Daily sentiment trend

```sql
SELECT
  DATE(created_at) AS date,
  prediction,
  COUNT(*) AS count
FROM predictions
GROUP BY DATE(created_at), prediction
ORDER BY date;
```

### History with pagination

```sql
SELECT * FROM predictions
WHERE input_text LIKE '%search_term%'
  AND prediction = 'positive'
ORDER BY created_at DESC
LIMIT 10 OFFSET 0;
```
