import random
import time
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

device_id = "ESP32_01"


def main():
    parser = argparse.ArgumentParser(description="Simulate a temperature and humidity sensor.")
    parser.add_argument("--samples", type=int, default=None, help="Stop after this many readings.")
    args = parser.parse_args()
    if args.samples is not None and args.samples < 1:
        parser.error("--samples must be at least 1")

    dataset = Path(__file__).resolve().parent.parent / "dataset"
    dataset.mkdir(parents=True, exist_ok=True)
    output = dataset / "sensor_readings.csv"
    needs_header = not output.exists() or output.stat().st_size == 0

    print("Virtual IoT Device Started")
    print("Saving readings to:", output)
    count = 0
    try:
        with output.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            if needs_header:
                writer.writerow(["timestamp_utc", "device_id", "temperature_c", "humidity_percent"])
            while True:
                temperature = round(random.uniform(22, 32), 1)
                humidity = round(random.uniform(45, 75), 1)
                writer.writerow([datetime.now(timezone.utc).isoformat(), device_id, temperature, humidity])
                stream.flush()
                print("----------------------")
                print("Device:", device_id)
                print("Temperature:", temperature, "°C")
                print("Humidity:", humidity, "%")
                count += 1
                if args.samples is not None and count >= args.samples:
                    break
                time.sleep(5)
    except KeyboardInterrupt:
        print("\nSimulation stopped.")


if __name__ == "__main__":
    main()
