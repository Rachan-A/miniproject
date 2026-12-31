# Virtual IoT sensor

The simulator generates synthetic temperature and humidity readings every five seconds and appends them to `dataset/sensor_readings.csv`. No hardware or external Python packages are required.

## Run on Windows

From this folder in the VS Code terminal, run

```powershell
py .\simulator\virtual_device.py
```

Press Ctrl+C to stop. To produce three readings and exit automatically, run

```powershell
py .\simulator\virtual_device.py --samples 3
```

The CSV contains UTC timestamps, device IDs, temperature in Celsius and humidity percentages. Each run appends to the existing file.
