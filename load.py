"""
load.py
Goal: Load clean_measurements.json into a SQLite database (hydrology.db)

We keep it simple:
1) Create DB file
2) Create tables (stations, measurements)
3) Insert station row
4) Insert measurement rows
"""

import json
import sqlite3
from datetime import datetime, timezone


INPUT_FILE = "clean_measurements.json"
DB_FILE = "hydrology.db"


def create_tables(conn: sqlite3.Connection) -> None:
    """
    Create tables if they don't exist yet.
    """
    conn.execute("PRAGMA foreign_keys = ON;")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS stations (
        station_id TEXT PRIMARY KEY,
        created_at TEXT
    );
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS measurements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        station_id TEXT NOT NULL,
        measure_id TEXT NOT NULL,
        datetime TEXT NOT NULL,
        date TEXT,
        value REAL,
        quality TEXT,
        completeness TEXT,
        loaded_at TEXT,
        FOREIGN KEY (station_id) REFERENCES stations(station_id)
    );
    """)

    # Prevent duplicates if you re-run load.py
    conn.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS ux_measurements
    ON measurements(station_id, measure_id, datetime);
    """)


def load() -> None:
    # 1) Read cleaned JSON
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    station_id = data["station_id"]
    rows = data["measurements"]

    # 2) Connect to SQLite (this creates the DB file if it doesn't exist)
    conn = sqlite3.connect(DB_FILE)

    try:
        # 3) Create tables
        create_tables(conn)

        # 4) Insert station (1 row)
        conn.execute("""
        INSERT INTO stations(station_id, created_at)
        VALUES(?, ?)
        ON CONFLICT(station_id) DO NOTHING;
        """, (station_id, datetime.now(timezone.utc).isoformat()))

        # 5) Insert measurements (many rows)
        conn.executemany("""
        INSERT OR IGNORE INTO measurements(
            station_id, measure_id, datetime, date, value, quality, completeness, loaded_at
        )
        VALUES(?, ?, ?, ?, ?, ?, ?, ?);
        """, [
            (
                r["station_id"],
                r["measure_id"],
                r["datetime"],
                r["date"],
                r["value"],
                r["quality"],
                r["completeness"],
                r["loaded_at"],
            )
            for r in rows
        ])

        conn.commit()

        # 6) Print counts (easy demo in interview)
        station_count = conn.execute("SELECT COUNT(*) FROM stations;").fetchone()[0]
        meas_count = conn.execute("SELECT COUNT(*) FROM measurements;").fetchone()[0]

        print("Loaded into:", DB_FILE)
        print("Stations rows:", station_count)
        print("Measurements rows:", meas_count)

    finally:
        conn.close()


if __name__ == "__main__":
    load()