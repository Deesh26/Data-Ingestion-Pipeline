from ingestion_pipeline.validation import validate_record


def base_record() -> dict:
    return {
        "record_id": "ev_1",
        "customer_id": "c_1",
        "event_type": "payment",
        "event_time": "2026-08-26T10:00:00Z",
        "amount": "12.50",
        "currency": "CAD",
    }


def test_valid_record_has_no_errors():
    assert validate_record(base_record()) == []


def test_negative_amount_is_rejected():
    record = base_record()
    record["amount"] = "-2.00"
    assert "amount must be non-negative" in validate_record(record)


def test_invalid_timestamp_is_rejected():
    record = base_record()
    record["event_time"] = "yesterday"
    assert "invalid event_time" in validate_record(record)


def test_missing_id_is_rejected():
    record = base_record()
    record["record_id"] = ""
    assert "missing record_id" in validate_record(record)
