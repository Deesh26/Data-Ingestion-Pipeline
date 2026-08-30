from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

REQUIRED_FIELDS = ("record_id", "customer_id", "event_type", "event_time")
ALLOWED_EVENTS = {"deposit", "withdrawal", "payment", "transfer", "login", "profile_update"}


def _is_iso_datetime(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except (TypeError, ValueError, AttributeError):
        return False


def validate_record(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        if record.get(field) in (None, ""):
            errors.append(f"missing {field}")

    event_type = str(record.get("event_type", "")).strip().lower()
    if event_type and event_type not in ALLOWED_EVENTS:
        errors.append("unsupported event_type")

    event_time = record.get("event_time")
    if event_time and not _is_iso_datetime(str(event_time)):
        errors.append("invalid event_time")

    amount = record.get("amount")
    if amount not in (None, ""):
        try:
            if Decimal(str(amount)) < 0:
                errors.append("amount must be non-negative")
        except (InvalidOperation, ValueError):
            errors.append("invalid amount")

    currency = str(record.get("currency", "")).strip()
    if currency and (len(currency) != 3 or not currency.isalpha()):
        errors.append("invalid currency")

    return errors
