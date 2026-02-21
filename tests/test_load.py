import sqlite3
import os
import load


def test_database_creation(tmp_path):
    # Create temporary DB file
    db_file = tmp_path / "test.db"

    # Connect manually to test table creation
    conn = sqlite3.connect(db_file)
    load.create_tables(conn)

    # Check tables exist
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table';"
    ).fetchall()

    table_names = [t[0] for t in tables]

    assert "stations" in table_names
    assert "measurements" in table_names

    conn.close()