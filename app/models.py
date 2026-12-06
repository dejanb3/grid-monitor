
from datetime import datetime

from pydantic import BaseModel, Field


class Station(BaseModel):
    id: int
    name: str
    nominal_voltage_kv: float
    max_current_a: float


class MeasurementIn(BaseModel):
    """ Ono sto uredjaj salje, Napon mora biti veci od 0, a struja ne sme biti negativna """

    voltage_kv: float = Field(gt=0, examples=[10.2])
    current_a: float = Field(ge=0, examples=[250.0])
    timestamp: datetime | None = None  # ako vreme nije poslato, server koristi trenutno vreme


class Measurement(BaseModel):
    id: int
    station_id: int
    voltage_kv: float
    current_a: float
    apparent_power_kva: float
    timestamp: datetime


class Alarm(BaseModel):
    id: int
    station_id: int
    measurement_id: int
    type: str
    message: str
    timestamp: datetime


class MeasurementResult(BaseModel):
    """Odgovor posle cuvanja merenja: sacuvano merenje i alarmi koje je izazvalo"""

    measurement: Measurement
    alarms: list[Alarm]