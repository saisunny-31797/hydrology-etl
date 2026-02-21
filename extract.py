"""
extract.py
Goal: Download readings for 2 parameters from 1 station and save as raw JSON.

Very simple steps:
1) Define API URLs
2) Call API
3) Save raw output to disk (so Transform step can use it)

Note:
We do NOT filter by date because sometimes the last 7 days has 0 readings.
Instead, we fetch a reasonable chunk and later pick the latest 10 in transform.py.
"""

import json
from datetime import datetime, timezone

import requests


# ---- 1) CONFIG (simple constants) ----

BASE_URL = "https://environment.data.gov.uk/hydrology"

# Station requested in the task (HIPPER_PARK ROAD BRIDGE_E_202312)
STATION_ID = "E64999A"

# Two measures from this station:
# - Dissolved Oxygen (mg/L)
# - Conductivity (µS/cm)
MEASURE_DO = "E64999A-do-i-subdaily-mgL"
MEASURE_COND = "E64999A-cond-i-subdaily-uS"

# Output file (raw extract)
OUTPUT_FILE = "raw_readings.json"


# ---- 2) HELPER: call the API for readings ----

def fetch_readings(measure_id: str) -> list[dict]:
    """
    Calls:
      /hydrology/id/measures/{measure_id}/readings.json

    We fetch a chunk of readings; transform.py will sort by dateTime and take latest 10.
    """
    url = f"{BASE_URL}/id/measures/{measure_id}/readings.json"

    params = {
        "_limit": 5000,  # fetch a reasonable chunk
    }

    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()  # if API fails, raise a clear error
    data = r.json()
    return data.get("items", [])


# ---- 3) MAIN extract function ----

def extract() -> dict:
    """
    Downloads raw readings for both measures and returns a dict:
    {
      "station_id": "...",
      "extracted_at": "...",
      "measures": {
         "<measure_id>": [ ... list of readings ... ],
         "<measure_id>": [ ... list of readings ... ]
      }
    }
    """
    do_readings = fetch_readings(MEASURE_DO)
    cond_readings = fetch_readings(MEASURE_COND)

    payload = {
        "station_id": STATION_ID,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "measures": {
            MEASURE_DO: do_readings,
            MEASURE_COND: cond_readings,
        },
    }
    return payload


# ---- 4) Run from command line ----

if __name__ == "__main__":
    payload = extract()

    # Save raw extract to a JSON file
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    # Print a friendly summary
    print("Saved:", OUTPUT_FILE)
    print("Station:", payload["station_id"])
    for measure_id, items in payload["measures"].items():
        print(measure_id, "readings:", len(items))