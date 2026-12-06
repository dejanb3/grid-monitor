
import random
import time

import httpx

API_URL = "http://localhost:8000"
STATION_IDS = [1, 2, 3]


def random_measurement() -> dict:
    
    if random.random() < 0.1:
        voltage = random.choice([random.uniform(8.0, 8.9), random.uniform(11.1, 12.0)])
    else:
        voltage = random.gauss(10.0, 0.2)
    current = random.uniform(100, 450)
    return {"voltage_kv": round(voltage, 2), "current_a": round(current, 1)}


def main() -> None:
    print(f"Sending measurements to {API_URL} (Ctrl+C to stop)")
    while True:
        for station_id in STATION_IDS:
            data = random_measurement()
            response = httpx.post(f"{API_URL}/stations/{station_id}/measurements", json=data)
            result = response.json()
            text = f"Station {station_id}: {data['voltage_kv']} kV, {data['current_a']} A"
            for alarm in result["alarms"]:
                text += f"  -> ALARM {alarm['type']}"
            print(text)
        time.sleep(2)


if __name__ == "__main__":
    main()
