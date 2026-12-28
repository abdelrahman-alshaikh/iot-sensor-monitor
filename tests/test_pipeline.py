import sqlite3

import pandas as pd
import pytest

from pipeline import clean, find_alerts, load, summarise


def make_raw(rows):
    return pd.DataFrame(rows, columns=["timestamp", "value"])


def test_clean_sorts_merges_repeats_and_drops_bad_rows():
    result, report = clean(make_raw([
        ("2024-01-01 00:05:00", "20"),
        ("2024-01-01 00:00:00", "10"),
        ("2024-01-01 00:05:00", "30"),
        ("not a time", "10"),
        ("2024-01-01 00:10:00", "broken"),
    ]))
    assert result["temperature"].tolist() == [10, 25]
    assert result["recorded_at"].is_monotonic_increasing
    assert report["rows with a bad time or value"] == 2
    assert report["repeated times merged"] == 1


@pytest.fixture
def database():
    """Ten steady days (89, 91, 89, ...) with one 3-hour drop on day 9."""
    times = pd.date_range("2024-01-01", periods=240, freq="h")
    values = [89.0 if i % 2 else 91.0 for i in range(240)]
    values[200:203] = [40.0, 40.0, 40.0]
    readings = pd.DataFrame({"recorded_at": times, "temperature": values})
    failures = pd.DataFrame({
        "window_start": ["2024-01-09 06:00:00", "2024-01-10 12:00:00"],
        "window_end": ["2024-01-09 12:00:00", "2024-01-10 18:00:00"],
    })
    connection = sqlite3.connect(":memory:")
    load(connection, readings, failures)
    yield connection
    connection.close()


def test_drop_becomes_one_alert(database):
    flagged, alerts, found = find_alerts(database)
    assert flagged["hour_start"].tolist() == [
        "2024-01-09 08:00:00", "2024-01-09 09:00:00", "2024-01-09 10:00:00"]
    assert len(alerts) == 1
    assert summarise(alerts, found) == {
        "failures found": 1, "known failures": 2, "alerts": 1, "false alerts": 0}


def test_alert_outside_a_known_window_is_false(database):
    database.execute("DELETE FROM known_failures WHERE window_start < '2024-01-10'")
    _, alerts, found = find_alerts(database)
    assert summarise(alerts, found)["false alerts"] == 1
    assert summarise(alerts, found)["failures found"] == 0


def test_nothing_is_flagged_without_a_week_of_history(database):
    database.execute("DELETE FROM readings WHERE recorded_at < '2024-01-05'")
    flagged, _, _ = find_alerts(database)
    assert flagged.empty
