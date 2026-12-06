
# Dozvoljeno odstupanje od nominalnog napona (10% = 0.10).
VOLTAGE_TOLERANCE = 0.10


def check_voltage(voltage_kv: float, nominal_voltage_kv: float) -> dict | None:
    """Vrati alarm ako je napon van opsega nominalni tolerancija, inace vrati None"""
    low_limit = nominal_voltage_kv * (1 - VOLTAGE_TOLERANCE)
    high_limit = nominal_voltage_kv * (1 + VOLTAGE_TOLERANCE)

    if voltage_kv < low_limit:
        return {
            "type": "UNDERVOLTAGE",
            "message": f"Voltage {voltage_kv:.2f} kV is below the limit of {low_limit:.2f} kV",
        }
    if voltage_kv > high_limit:
        return {
            "type": "OVERVOLTAGE",
            "message": f"Voltage {voltage_kv:.2f} kV is above the limit of {high_limit:.2f} kV",
        }
    return None


def check_measurement(station: dict, voltage_kv: float, current_a: float) -> list[dict]:
    """pokreni sva pravila alarma za jedno merenje i vrati listu alarma"""
    alarms = []

    voltage_alarm = check_voltage(voltage_kv, station["nominal_voltage_kv"])
    if voltage_alarm:
        alarms.append(voltage_alarm)

    # Nova pravila (na primer za preopterećenje) dodaju se ovde.

    return alarms