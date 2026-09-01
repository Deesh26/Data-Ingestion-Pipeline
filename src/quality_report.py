from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "output" / "analytics.db"
OUT = ROOT / "output" / "data_quality_summary.csv"


def main() -> None:
    conn = sqlite3.connect(DB)
    runs = pd.read_sql_query(
        """
        SELECT
            run_id, source, records_read, records_valid, records_invalid,
            records_duplicate, records_loaded,
            ROUND(100.0 * records_invalid / NULLIF(records_read, 0), 2) AS invalid_pct,
            ROUND(100.0 * records_duplicate / NULLIF(records_read, 0), 2) AS duplicate_pct,
            duration_ms, status, started_at
        FROM pipeline_runs
        ORDER BY run_id DESC
        """,
        conn,
    )
    breakdown = pd.read_sql_query(
        """
        SELECT market, event_type, COUNT(*) AS event_count,
               ROUND(SUM(COALESCE(amount,0)), 2) AS total_amount
        FROM events
        GROUP BY market, event_type
        ORDER BY event_count DESC
        """,
        conn,
    )
    conn.close()

    runs.to_csv(OUT, index=False)
    print("Run reconciliation")
    print(runs.to_string(index=False))
    print("\nLoaded-data distribution")
    print(breakdown.head(12).to_string(index=False))
    print(f"\nSaved {OUT}")


if __name__ == "__main__":
    main()
