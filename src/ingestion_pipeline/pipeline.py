import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .database import Database
from .logging_utils import build_logger
from .transform import normalize_record
from .validation import validate_record


class IngestionPipeline:
    def __init__(self, database_path: Path, quarantine_path: Path, log_path: Path):
        self.database = Database(database_path)
        self.quarantine_path = quarantine_path
        self.logger = build_logger(log_path)

    def close(self) -> None:
        self.database.close()

    def _quarantine(self, record: dict[str, Any], errors: list[str], source: str) -> None:
        self.quarantine_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"source": source, "errors": errors, "record": record}
        with self.quarantine_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, default=str) + "\n")

    def run(self, records: list[dict[str, Any]], source: str) -> dict[str, Any]:
        start = time.perf_counter()
        started_at = datetime.now(timezone.utc).isoformat()

        metrics = {
            "source": source,
            "records_read": len(records),
            "records_valid": 0,
            "records_invalid": 0,
            "records_duplicate": 0,
            "records_loaded": 0,
            "duration_ms": 0,
            "status": "success",
            "started_at": started_at,
        }

        try:
            for raw_record in records:
                errors = validate_record(raw_record)
                if errors:
                    metrics["records_invalid"] += 1
                    self._quarantine(raw_record, errors, source)
                    continue

                metrics["records_valid"] += 1
                record = normalize_record(raw_record, source)
                if self.database.insert_event(record):
                    metrics["records_loaded"] += 1
                else:
                    metrics["records_duplicate"] += 1
        except Exception:
            metrics["status"] = "failed"
            raise
        finally:
            metrics["duration_ms"] = int((time.perf_counter() - start) * 1000)
            self.database.record_run(metrics)
            self.logger.info("pipeline run complete", extra={"metrics": metrics})

        return metrics
