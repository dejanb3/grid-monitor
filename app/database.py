"""SQLite baza: konekcija, tabele i početni podaci."""

import os
import sqlite3

# Baza je jedan fajl, putanja može da se promeni preko promenljive okruzenja
DB_PATH = os.getenv("GRID_DB_PATH", "grid_monitor.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS stations (
    id                 INTEGER PRIMARY KEY,
    name               TEXT    NOT NULL,
    nominal_voltage_kv REAL    NOT NULL,
    max_current_a      REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS measurements (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id         INTEGER NOT NULL REFERENCES stations(id),
    voltage_kv         REAL    NOT NULL,
    current_a          REAL    NOT NULL,
    apparent_power_kva REAL    NOT NULL,
    timestamp          TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS alarms (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id     INTEGER NOT NULL REFERENCES stations(id),
    measurement_id INTEGER NOT NULL REFERENCES measurements(id),
    type           TEXT    NOT NULL,
    message        TEXT    NOT NULL,
    timestamp      TEXT    NOT NULL
);
"""

# Tri primer trafostanice distributivna mreza 10 kV
STARTING_STATIONS = [
    (1, "Substation North", 10.0, 400.0),
    (2, "Substation Center", 10.0, 630.0),
    (3, "Substation South", 10.0, 400.0),
]


def connect() -> sqlite3.Connection:
    """Otvori konekciju na bazu. Redovi se mogu čitati kao rečnici: row["name"]."""
    # check_same_thread=False: FastAPI moze da otvori konekciju u jednoj niti,
    # a da je koristi u drugoj dok obrađuje isti zahtev
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Napravi tabele i dodaj primer stanice ako ne postoje."""
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT OR IGNORE INTO stations (id, name, nominal_voltage_kv, max_current_a) "
            "VALUES (?, ?, ?, ?)",
            STARTING_STATIONS,
        )
        conn.commit()
    finally:
        conn.close()


def get_db():
    """FastAPI dependency: svaki zahtev dobija svoju konekciju, koja se posle zahteva zatvara."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()