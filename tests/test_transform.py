import json
import transform


def test_pick_latest_10():
    # Create 20 fake readings
    readings = [
        {"dateTime": f"2026-01-01T00:{i:02d}:00Z", "value": i}
        for i in range(20)
    ]

    latest = transform.pick_latest_n(readings, 10)

    # Should return 10 items
    assert len(latest) == 10

    # Should contain values 10–19
    assert latest[0]["value"] == 10
    assert latest[-1]["value"] == 19