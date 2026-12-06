# Grid Monitor API

A small REST API for monitoring measurements from electrical substations.
Devices send voltage and current readings, the API stores them, calculates
apparent power and automatically raises an alarm when the voltage leaves the
allowed range (nominal ±10%).

It is a simplified version of the monitoring part of a SCADA / distribution
management system, built to practise backend development with Python.

## Features

- List of substations (three example 10 kV stations are created on startup)
- Receive measurements (voltage in kV, current in A)
- Three-phase apparent power: `S = √3 · U · I`
- Automatic **UNDERVOLTAGE** and **OVERVOLTAGE** alarms
- Measurement history, latest measurement, and alarm list with filtering by station
- Input validation (for example, voltage must be positive)
- Interactive API documentation at `/docs`
- Automated tests with pytest, run on GitHub Actions after every push
- Simulator script that sends random measurements, including occasional faults

## Tech stack

Python · FastAPI · Pydantic · SQLite · pytest · GitHub Actions

## Project structure

```
app/
  main.py       # API endpoints
  models.py     # Pydantic models (request and response shapes)
  database.py   # SQLite connection, tables and example stations
  alarms.py     # Alarm rules (plain Python, easy to test)
tests/
  test_alarms.py  # unit tests for the alarm rules
  test_api.py     # tests that call the API endpoints
simulate.py     # sends random measurements to the running API
```

## Running locally

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt

uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to see and try all endpoints.

To generate data, run the simulator in a second terminal (with the virtual environment activated):

```bash
python simulate.py
```

## Running the tests

```bash
pytest -v
```

## API overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/stations` | List all stations |
| GET  | `/stations/{id}` | One station |
| POST | `/stations/{id}/measurements` | Add a measurement, returns any alarms it caused |
| GET  | `/stations/{id}/measurements?limit=50` | Measurement history, newest first |
| GET  | `/stations/{id}/latest` | Latest measurement |
| GET  | `/alarms?station_id=1` | Alarms, optionally for one station |

Example request:

```bash
curl -X POST http://localhost:8000/stations/1/measurements \
  -H "Content-Type: application/json" \
  -d '{"voltage_kv": 11.5, "current_a": 250}'
```

The response contains the saved measurement and an `OVERVOLTAGE` alarm.

## Possible improvements

- Overcurrent alarm based on each station's `max_current_a`
- Filtering noisy measurements (for example a moving average) before checking limits
- A simple web page with charts
- Authentication for devices and users
- PostgreSQL instead of SQLite, and a Docker setup
