"""Clean sensor readings, load them into SQLite, and look for unusual hours.

Run:  python pipeline.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
SQL = ROOT / "sql"
OUTPUT = ROOT / "output"
LIMIT = 3.0  # standard deviations; a common starting value, not tuned


def clean(raw):
    """Return (clean readings, report of what was changed)."""
    data = raw.copy()
    data["recorded_at"] = pd.to_datetime(data["timestamp"], errors="coerce")
    data["temperature"] = pd.to_numeric(data["value"], errors="coerce")

    valid = data.dropna(subset=["recorded_at", "temperature"])
    # The same time can appear twice with different values. We cannot know which
    # one is right, so we keep their average.
    result = valid.groupby("recorded_at", as_index=False)["temperature"].mean()

    report = {
        "rows in file": len(raw),
        "rows with a bad time or value": len(raw) - len(valid),
        "repeated times merged": len(valid) - len(result),
        "rows loaded": len(result),
    }
    return result, report


def load(connection, readings, failures):
    connection.executescript((SQL / "01_schema.sql").read_text())
    rows = readings.assign(
        recorded_at=readings["recorded_at"].dt.strftime("%Y-%m-%d %H:%M:%S")
    )
    rows.to_sql("readings", connection, if_exists="append", index=False)
    failures.to_sql("known_failures", connection, if_exists="append", index=False)
    connection.executescript((SQL / "02_hourly.sql").read_text())


def find_alerts(connection, limit=LIMIT):
    """Return (flagged hours, alerts, known failures with first detection)."""
    flagged = pd.read_sql(
        (SQL / "03_flagged_hours.sql").read_text(), connection, params={"limit": limit}
    )
    flagged.to_sql("flagged_hours", connection, if_exists="replace", index=False)
    alerts = pd.read_sql((SQL / "04_alerts.sql").read_text(), connection)
    found = pd.read_sql((SQL / "05_failures_found.sql").read_text(), connection)
    return flagged, alerts, found


def summarise(alerts, found):
    return {
        "failures found": int(found["first_flagged_hour"].notna().sum()),
        "known failures": len(found),
        "alerts": len(alerts),
        "false alerts": int((alerts["matches_known_failure"] == 0).sum()),
    }


def main():
    OUTPUT.mkdir(exist_ok=True)
    readings, report = clean(pd.read_csv(ROOT / "data" / "machine_temperature.csv"))
    failures = pd.read_csv(ROOT / "data" / "known_failures.csv")

    print("Cleaning")
    for name, count in report.items():
        print(f"  {name}: {count}")

    connection = sqlite3.connect(OUTPUT / "sensors.db")
    try:
        load(connection, readings, failures)

        print("\nEffect of the limit")
        rows = []
        for limit in (2.0, 2.5, 3.0, 3.5, 4.0):
            _, alerts, found = find_alerts(connection, limit)
            rows.append({"limit": limit, **summarise(alerts, found)})
        print(pd.DataFrame(rows).to_string(index=False))

        flagged, alerts, found = find_alerts(connection)
        hourly = pd.read_sql("SELECT * FROM hourly ORDER BY hour_number", connection)
        connection.commit()
    finally:
        connection.close()

    print(f"\nAlerts with limit {LIMIT}")
    print(alerts.to_string(index=False))
    print("\nKnown failures")
    print(found.to_string(index=False))
    alerts.to_csv(OUTPUT / "alerts.csv", index=False)

    from chart import draw
    draw(hourly, flagged, failures, OUTPUT / "temperature.png")


if __name__ == "__main__":
    main()
