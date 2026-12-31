import csv
import random
from datetime import datetime, timezone
from pathlib import Path

DATASET = Path(__file__).resolve().parent.parent / "dataset" / "sensor_readings.csv"
FIELDS = ["timestamp_utc", "device_id", "temperature_c", "humidity_percent"]


def make_reading():
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "device_id": "ESP32_01",
        "temperature_c": round(random.uniform(22, 32), 1),
        "humidity_percent": round(random.uniform(45, 75), 1),
    }


def append_csv(reading):
    DATASET.parent.mkdir(parents=True, exist_ok=True)
    has_header = DATASET.exists() and DATASET.stat().st_size > 0
    with DATASET.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if not has_header:
            writer.writeheader()
        writer.writerow(reading)


def recent_csv(limit):
    if not DATASET.exists():
        return []
    with DATASET.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    result = []
    for row in rows[-limit:]:
        try:
            result.append({
                "timestamp_utc": row["timestamp_utc"],
                "device_id": row["device_id"],
                "temperature_c": float(row["temperature_c"]),
                "humidity_percent": float(row["humidity_percent"]),
            })
        except (KeyError, TypeError, ValueError):
            continue
    return result
