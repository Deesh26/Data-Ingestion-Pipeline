import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from run_pipeline import validate


def row(**overrides):
    base = {
        "event_id": "evt-1",
        "event_time": "2026-07-01T10:00:00",
        "market": "Toronto",
        "event_type": "ride_completed",
        "driver_id": "drv-1",
        "amount": 12.0,
        "source": "marketplace_api",
    }
    base.update(overrides)
    return pd.Series(base)


def test_valid_row():
    assert validate(row())[0] is True


def test_invalid_timestamp():
    ok, reason = validate(row(event_time="bad"))
    assert not ok
    assert reason == "invalid_event_time"


def test_negative_amount():
    ok, reason = validate(row(amount=-1))
    assert not ok
    assert reason == "negative_amount"
