from datetime import datetime, timezone
from decimal import Decimal
from typing import Any


def normalize_record(record: dict[str, Any], source: str) -> dict[str, Any]:
    normalized = {
        "record_id": str(record["record_id"]).strip(),
        "customer_id": str(record["customer_id"]).strip(),
        "event_type": str(record["event_type"]).strip().lower(),
        "event_time": str(record["event_time"]).strip(),
        "amount": None,
        "currency": None,
        "country": None,
        "source": source,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
    }

    if record.get("amount") not in (None, ""):
        normalized["amount"] = float(Decimal(str(record["amount"])))

    if record.get("currency") not in (None, ""):
        normalized["currency"] = str(record["currency"]).strip().upper()

    if record.get("country") not in (None, ""):
        normalized["country"] = str(record["country"]).strip().upper()

    return normalized
