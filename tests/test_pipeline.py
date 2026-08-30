import json
from pathlib import Path

from ingestion_pipeline.pipeline import IngestionPipeline


def make_pipeline(tmp_path: Path) -> IngestionPipeline:
    return IngestionPipeline(
        tmp_path / "test.db",
        tmp_path / "quarantine.jsonl",
        tmp_path / "pipeline.log",
    )


def test_pipeline_loads_valid_and_quarantines_invalid(tmp_path):
    pipeline = make_pipeline(tmp_path)
    records = [
        {
            "record_id": "ev_1",
            "customer_id": "c_1",
            "event_type": "payment",
            "event_time": "2026-08-26T10:00:00Z",
            "amount": "20.00",
            "currency": "cad",
        },
        {
            "record_id": "ev_2",
            "customer_id": "c_2",
            "event_type": "payment",
            "event_time": "bad-time",
            "amount": "10.00",
            "currency": "CAD",
        },
    ]

    try:
        metrics = pipeline.run(records, "test_source")
        assert metrics["records_loaded"] == 1
        assert metrics["records_invalid"] == 1
        assert pipeline.database.event_count() == 1

        lines = (tmp_path / "quarantine.jsonl").read_text().strip().splitlines()
        quarantined = json.loads(lines[0])
        assert quarantined["record"]["record_id"] == "ev_2"
    finally:
        pipeline.close()


def test_pipeline_is_idempotent_for_duplicate_ids(tmp_path):
    pipeline = make_pipeline(tmp_path)
    record = {
        "record_id": "ev_1",
        "customer_id": "c_1",
        "event_type": "deposit",
        "event_time": "2026-08-26T10:00:00Z",
        "amount": "100.00",
        "currency": "CAD",
    }

    try:
        first = pipeline.run([record], "batch_a")
        second = pipeline.run([record], "batch_b")

        assert first["records_loaded"] == 1
        assert second["records_duplicate"] == 1
        assert pipeline.database.event_count() == 1
    finally:
        pipeline.close()
