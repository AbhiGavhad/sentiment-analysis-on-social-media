-- Sentiment Analysis Database Schema
-- SQLite DDL Reference

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source VARCHAR(50) NOT NULL CHECK (source IN ('reddit', 'twitter', 'custom_text')),
    input_text TEXT NOT NULL,
    prediction VARCHAR(20) NOT NULL CHECK (prediction IN ('positive', 'negative', 'neutral')),
    confidence REAL NOT NULL CHECK (confidence >= 0.0 AND confidence <= 1.0),
    vader_compound REAL,
    processing_time_ms REAL NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON predictions (created_at);
CREATE INDEX IF NOT EXISTS idx_predictions_prediction ON predictions (prediction);
CREATE INDEX IF NOT EXISTS idx_predictions_source ON predictions (source);

CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS model_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name VARCHAR(100) NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    accuracy REAL NOT NULL,
    trained_at DATETIME NOT NULL,
    dataset_name VARCHAR(200),
    feature_count INTEGER,
    notes TEXT
);
