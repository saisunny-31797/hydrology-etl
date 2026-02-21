"""
transform.py
Goal: Read raw_readings.json, pick the latest 10 readings per measure, clean fields,
and save clean_measurements.json

Transformations we do (simple + easy to explain):
1) Sort readings by dateTime
2) Take latest 10
3) Keep only important fields and ensure value is float
"""

import json
from datetime import datetime, timezone


INPUT_FILE = "raw_readings.json"
OUTPUT_FILE = "clean_measurements.json"
LATEST_N = 10


def pick_latest_n(readings: list[dict], n: int) -> list[dict]:
    """
    Sort by dateTime and take the last n.
    If dateTime is missing, it will sort earlier and likely be dropped.
    """
    readings_sorted = sorted(readings, key=lambda r: r.get("dateTime") or "")
    return readings_sorted[-n:]


def clean_reading(measure_id: str, station_id: str, r: dict) -> dict | None:
    """
    Keep only fields we want. If value is missing, return None (skip).
    """
    if r.get("value") is None:
        return None

    return {
        "station_id": station_id,
        "measure_id": measure_id,
        "datetime": r.get("dateTime"),
        "date": r.get("date"),
        "value": float(r["value"]),
        "quality": r.get("quality"),
        "completeness": r.get("completeness"),
        "loaded_at": datetime.now(timezone.utc).isoformat(),
    }


def transform() -> dict:
    # 1) Read raw file
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    station_id = raw["station_id"]
    measures = raw["measures"]

    # 2) Build cleaned output
    cleaned_rows = []

    for measure_id, readings in measures.items():
        latest = pick_latest_n(readings, LATEST_N)

        for r in latest:
            row = clean_reading(measure_id, station_id, r)
            if row is not None:
                cleaned_rows.append(row)

    # 3) Final payload
    out = {
        "station_id": station_id,
        "transformed_at": datetime.now(timezone.utc).isoformat(),
        "row_count": len(cleaned_rows),
        "measurements": cleaned_rows,
    }
    return out


if __name__ == "__main__":
    out = transform()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("Saved:", OUTPUT_FILE)
    print("Rows:", out["row_count"])