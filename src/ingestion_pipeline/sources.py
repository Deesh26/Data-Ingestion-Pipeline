import csv
import json
from pathlib import Path
from typing import Any

import requests


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def read_json(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, list):
        raise ValueError("JSON source must contain a list of records")
    return payload


def read_api(url: str, items_key: str | None = None, timeout: int = 15) -> list[dict[str, Any]]:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    if items_key:
        payload = payload[items_key]

    if not isinstance(payload, list):
        raise ValueError("API response must resolve to a list of records")
    return payload
