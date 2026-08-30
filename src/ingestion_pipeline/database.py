import sqlite3
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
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

CREATE TABLE IF NOT EXISTS pipeline_runs (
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
"""


class Database:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)

    def close(self) -> None:
        self.connection.close()

    def insert_event(self, record: dict[str, Any]) -> bool:
        cursor = self.connection.execute(
            """
            INSERT OR IGNORE INTO events (
                record_id, customer_id, event_type, event_time,
                amount, currency, country, source, ingested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["record_id"],
                record["customer_id"],
                record["event_type"],
                record["event_time"],
                record["amount"],
                record["currency"],
                record["country"],
                record["source"],
                record["ingested_at"],
            ),
        )
        self.connection.commit()
        return cursor.rowcount == 1

    def record_run(self, metrics: dict[str, Any]) -> None:
        self.connection.execute(
            """
            INSERT INTO pipeline_runs (
                source, records_read, records_valid, records_invalid,
                records_duplicate, records_loaded, duration_ms, status, started_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                metrics["source"],
                metrics["records_read"],
                metrics["records_valid"],
                metrics["records_invalid"],
                metrics["records_duplicate"],
                metrics["records_loaded"],
                metrics["duration_ms"],
                metrics["status"],
                metrics["started_at"],
            ),
        )
        self.connection.commit()

    def event_count(self) -> int:
        row = self.connection.execute("SELECT COUNT(*) AS count FROM events").fetchone()
        return int(row["count"])

    def recent_runs(self, limit: int = 10) -> list[dict[str, Any]]:
        rows = self.connection.execute(
            "SELECT * FROM pipeline_runs ORDER BY run_id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
