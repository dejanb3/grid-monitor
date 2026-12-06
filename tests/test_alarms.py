

from app.alarms import check_measurement, check_voltage

STATION = {"nominal_voltage_kv": 10.0, "max_current_a": 400.0}


def test_normal_voltage_gives_no_alarm():
    assert check_voltage(10.0, 10.0) is None


def test_voltage_exactly_on_the_limit_gives_no_alarm():
    assert check_voltage(9.0, 10.0) is None
    assert check_voltage(11.0, 10.0) is None


def test_low_voltage_gives_undervoltage_alarm():
    alarm = check_voltage(8.5, 10.0)
    assert alarm["type"] == "UNDERVOLTAGE"


def test_high_voltage_gives_overvoltage_alarm():
    alarm = check_voltage(11.5, 10.0)
    assert alarm["type"] == "OVERVOLTAGE"


def test_check_measurement_returns_list_of_alarms():
    assert check_measurement(STATION, voltage_kv=10.0, current_a=200) == []
    alarms = check_measurement(STATION, voltage_kv=12.0, current_a=200)
    assert [a["type"] for a in alarms] == ["OVERVOLTAGE"]
