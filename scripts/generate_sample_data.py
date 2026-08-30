import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

EVENT_TYPES = ["payment", "deposit", "withdrawal", "transfer", "login"]
CURRENCIES = ["CAD", "USD"]


def main(count: int = 500) -> None:
    random.seed(26)
    output = Path("sample_data/generated_events.csv")
    start = datetime(2026, 8, 1, tzinfo=timezone.utc)

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "record_id",
                "customer_id",
                "event_type",
                "event_time",
                "amount",
                "currency",
                "country",
            ],
        )
        writer.writeheader()

        for index in range(count):
            event_type = random.choice(EVENT_TYPES)
            has_amount = event_type not in {"login"}
            writer.writerow(
                {
                    "record_id": f"gen_{index:05d}",
                    "customer_id": f"c_{random.randint(100, 180)}",
                    "event_type": event_type,
                    "event_time": (start + timedelta(minutes=index * 11)).isoformat(),
                    "amount": round(random.uniform(5, 1500), 2) if has_amount else "",
                    "currency": random.choice(CURRENCIES) if has_amount else "",
                    "country": random.choice(["CA", "US"]),
                }
            )

    print(f"wrote {count} records to {output}")


if __name__ == "__main__":
    main()
