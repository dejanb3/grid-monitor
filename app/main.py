
import math
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Query

from app.alarms import check_measurement
from app.database import get_db, init_db
from app.models import Alarm, Measurement, MeasurementIn, MeasurementResult, Station


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # izvrši se jednom, kada se server pokrene
    yield


app = FastAPI(
    title="Grid Monitor API",
    description="Simple monitoring of substation measurements with automatic voltage alarms.",
    version="1.0.0",
    lifespan=lifespan,
)


def to_utc_text(value: datetime | None) -> str:
    """Sva vremena čuvamo u UTC-u da bi sortiranje po vremenu bilo tacno, vreme bez zone smatra se UTC-om."""
    if value is None:
        value = datetime.now(timezone.utc)
    elif value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def get_station_or_404(conn: sqlite3.Connection, station_id: int) -> dict:
    row = conn.execute("SELECT * FROM stations WHERE id = ?", (station_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
    return dict(row)


@app.get("/stations", response_model=list[Station])
def list_stations(conn: sqlite3.Connection = Depends(get_db)):
    rows = conn.execute("SELECT * FROM stations ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.get("/stations/{station_id}", response_model=Station)
def get_station(station_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return get_station_or_404(conn, station_id)


@app.post(
    "/stations/{station_id}/measurements",
    response_model=MeasurementResult,
    status_code=201,
)
def add_measurement(
    station_id: int,
    data: MeasurementIn,
    conn: sqlite3.Connection = Depends(get_db),
):
    station = get_station_or_404(conn, station_id)
    timestamp = to_utc_text(data.timestamp)

    # Trofazna prividna snaga: S = √3 · U · I  (kV · A = kVA)
    apparent_power_kva = round(math.sqrt(3) * data.voltage_kv * data.current_a, 2)

    cursor = conn.execute(
        "INSERT INTO measurements (station_id, voltage_kv, current_a, apparent_power_kva, timestamp) "
        "VALUES (?, ?, ?, ?, ?)",
        (station_id, data.voltage_kv, data.current_a, apparent_power_kva, timestamp),
    )
    measurement_id = cursor.lastrowid

    saved_alarms = []
    for alarm in check_measurement(station, data.voltage_kv, data.current_a):
        cursor = conn.execute(
            "INSERT INTO alarms (station_id, measurement_id, type, message, timestamp) "
            "VALUES (?, ?, ?, ?, ?)",
            (station_id, measurement_id, alarm["type"], alarm["message"], timestamp),
        )
        saved_alarms.append(
            {
                "id": cursor.lastrowid,
                "station_id": station_id,
                "measurement_id": measurement_id,
                "timestamp": timestamp,
                **alarm,
            }
        )

    conn.commit()

    measurement = {
        "id": measurement_id,
        "station_id": station_id,
        "voltage_kv": data.voltage_kv,
        "current_a": data.current_a,
        "apparent_power_kva": apparent_power_kva,
        "timestamp": timestamp,
    }
    return {"measurement": measurement, "alarms": saved_alarms}


@app.get("/stations/{station_id}/measurements", response_model=list[Measurement])
def list_measurements(
    station_id: int,
    limit: int = Query(default=50, ge=1, le=1000),
    conn: sqlite3.Connection = Depends(get_db),
):
    """Istorija merenja za jednu stanicu, od najnovijeg."""
    get_station_or_404(conn, station_id)
    rows = conn.execute(
        "SELECT * FROM measurements WHERE station_id = ? ORDER BY timestamp DESC, id DESC LIMIT ?",
        (station_id, limit),
    ).fetchall()
    return [dict(row) for row in rows]


@app.get("/stations/{station_id}/latest", response_model=Measurement)
def latest_measurement(station_id: int, conn: sqlite3.Connection = Depends(get_db)):
    get_station_or_404(conn, station_id)
    row = conn.execute(
        "SELECT * FROM measurements WHERE station_id = ? ORDER BY timestamp DESC, id DESC LIMIT 1",
        (station_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="No measurements yet for this station")
    return dict(row)


@app.get("/alarms", response_model=list[Alarm])
def list_alarms(
    station_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=1000),
    conn: sqlite3.Connection = Depends(get_db),
):
    """Svi alarmi, od najnovijeg. Mogu se filtrirati po stanici."""
    if station_id is None:
        rows = conn.execute(
            "SELECT * FROM alarms ORDER BY timestamp DESC, id DESC LIMIT ?", (limit,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM alarms WHERE station_id = ? ORDER BY timestamp DESC, id DESC LIMIT ?",
            (station_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]