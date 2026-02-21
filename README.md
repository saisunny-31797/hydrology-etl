# Hydrology ETL (Simple)

This project builds a simple ETL pipeline using the Environment Agency Hydrology Data Explorer API.

## What it does
- Extracts readings for two measures (Dissolved Oxygen + Conductivity) for station `E64999A`
- Transforms the data to keep the latest 10 readings per measure
- Loads the results into SQLite (`hydrology.db`) using two tables:
  - `stations`
  - `measurements`

## Files
- `extract.py` -> downloads raw data to `raw_readings.json`
- `transform.py` -> selects latest 10 per measure to `clean_measurements.json`
- `load.py` -> creates `hydrology.db` and loads tables

## Setup (Windows / VS Code)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt