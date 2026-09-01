DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS pipeline_runs;

CREATE TABLE events (
    event_id TEXT PRIMARY KEY,
    event_time TEXT NOT NULL,
    market TEXT NOT NULL,
    event_type TEXT NOT NULL,
    driver_id TEXT NOT NULL,
    amount REAL,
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
