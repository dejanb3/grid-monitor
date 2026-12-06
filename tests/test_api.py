"""API tests: send real HTTP requests to the app and check the responses."""


def test_list_stations(client):
    response = client.get("/stations")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_unknown_station_returns_404(client):
    assert client.get("/stations/999").status_code == 404
    assert client.post("/stations/999/measurements", json={"voltage_kv": 10, "current_a": 100}).status_code == 404


def test_add_normal_measurement(client):
    response = client.post("/stations/1/measurements", json={"voltage_kv": 10.0, "current_a": 100.0})
    assert response.status_code == 201
    body = response.json()
    assert body["alarms"] == []
    # S = sqrt(3) * 10 kV * 100 A = 1732.05 kVA
    assert body["measurement"]["apparent_power_kva"] == 1732.05


def test_high_voltage_creates_alarm(client):
    response = client.post("/stations/2/measurements", json={"voltage_kv": 11.5, "current_a": 200.0})
    assert response.json()["alarms"][0]["type"] == "OVERVOLTAGE"

    alarms = client.get("/alarms", params={"station_id": 2}).json()
    assert len(alarms) == 1
    assert client.get("/alarms", params={"station_id": 1}).json() == []


def test_invalid_data_is_rejected(client):
    # Negative voltage and text instead of a number are both rejected with 422.
    assert client.post("/stations/1/measurements", json={"voltage_kv": -5, "current_a": 100}).status_code == 422
    assert client.post("/stations/1/measurements", json={"voltage_kv": "abc", "current_a": 100}).status_code == 422


def test_history_and_latest(client):
    client.post("/stations/1/measurements", json={"voltage_kv": 10.0, "current_a": 100, "timestamp": "2026-01-01T10:00:00Z"})
    client.post("/stations/1/measurements", json={"voltage_kv": 10.1, "current_a": 120, "timestamp": "2026-01-01T10:05:00Z"})

    history = client.get("/stations/1/measurements").json()
    assert [m["voltage_kv"] for m in history] == [10.1, 10.0]  

    latest = client.get("/stations/1/latest").json()
    assert latest["voltage_kv"] == 10.1


def test_latest_without_measurements_returns_404(client):
    assert client.get("/stations/3/latest").status_code == 404
