from pathlib import Path
from datetime import datetime, timedelta
import random
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

random.seed(21)
rows = []
markets = ["Toronto", "Vancouver", "Montreal", "Calgary"]
types = ["ride_completed", "incentive_paid", "driver_online", "ride_cancelled"]
start = datetime(2026, 7, 1, 8, 0, 0)

for i in range(1200):
    event_time = start + timedelta(minutes=i * 7)
    market = random.choice(markets)
    event_type = random.choice(types)
    amount = round(random.uniform(4, 45), 2) if event_type in {"ride_completed", "incentive_paid"} else 0.0
    rows.append({
        "event_id": f"evt-{i:06d}",
        "event_time": event_time.isoformat(),
        "market": market,
        "event_type": event_type,
        "driver_id": f"drv-{random.randint(1, 350):05d}",
        "amount": amount,
        "source": "marketplace_api",
    })

# Controlled quality issues
rows[15]["event_time"] = "not-a-timestamp"
rows[80]["driver_id"] = ""
rows[140]["amount"] = -15.0
rows.append(dict(rows[200]))  # duplicate event_id

pd.DataFrame(rows).to_csv(DATA / "events.csv", index=False)
print(f"Generated {len(rows):,} synthetic events.")
