CREATE TABLE events (
    record_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    event_time TEXT NOT NULL,
    amount REAL,
    currency TEXT,
    country TEXT,
    source TEXT NOT NULL,
    ingested_at TEXT NOT NULL
);

CREATE TABLE pipeline_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    records_read INTEGER NOT NULL,
    records_valid INTEGER NOT NULL,
    records_invalid INTEGER NOT NULL,
    records_duplicate INTEGER NOT NULL,
    records_loaded INTEGER NOT NULL,
    duration_ms INTEGER NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL
);
