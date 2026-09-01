from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sqlite3
import time
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "events.csv"
DB = ROOT / "output" / "analytics.db"
QUAR = ROOT / "output" / "quarantine.csv"

REQUIRED = ["event_id", "event_time", "market", "event_type", "driver_id", "source"]


def validate(row: pd.Series) -> tuple[bool, str]:
    for field in REQUIRED:
        if pd.isna(row[field]) or str(row[field]).strip() == "":
            return False, f"missing_{field}"
    try:
        pd.Timestamp(row["event_time"])
    except Exception:
        return False, "invalid_event_time"
    if pd.notna(row["amount"]) and float(row["amount"]) < 0:
        return False, "negative_amount"
    return True, ""


def main() -> None:
    started = datetime.now()
    tic = time.perf_counter()
    DB.parent.mkdir(exist_ok=True)

    if DB.exists():
        DB.unlink()
    conn = sqlite3.connect(DB)
    conn.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))

    df = pd.read_csv(DATA)
    valid_rows = []
    quarantine = []
    seen = set()
    duplicates = 0

    for _, row in df.iterrows():
        ok, reason = validate(row)
        if not ok:
            item = row.to_dict()
            item["validation_reason"] = reason
            quarantine.append(item)
            continue

        event_id = str(row["event_id"])
        if event_id in seen:
            duplicates += 1
            continue
        seen.add(event_id)

        item = row.to_dict()
        item["ingested_at"] = datetime.now().isoformat(timespec="seconds")
        valid_rows.append(item)

    pd.DataFrame(valid_rows).to_sql("events", conn, if_exists="append", index=False)
    pd.DataFrame(quarantine).to_csv(QUAR, index=False)

    duration_ms = int((time.perf_counter() - tic) * 1000)
    conn.execute(
        """INSERT INTO pipeline_runs
           (source, records_read, records_valid, records_invalid, records_duplicate,
            records_loaded, duration_ms, status, started_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            "events.csv", len(df), len(valid_rows) + duplicates, len(quarantine),
            duplicates, len(valid_rows), duration_ms, "success",
            started.isoformat(timespec="seconds")
        ),
    )
    conn.commit()
    conn.close()

    print(
        f"read={len(df)} loaded={len(valid_rows)} invalid={len(quarantine)} "
        f"duplicates={duplicates} duration_ms={duration_ms}"
    )


if __name__ == "__main__":
    main()
