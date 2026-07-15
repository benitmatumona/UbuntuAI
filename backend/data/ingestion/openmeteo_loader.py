import csv
import os
import requests

# saves file in data folder
path = os.path.join(os.path.dirname(__file__), "..", "data", "openmeteo_sample.csv")

# johannesburg coordinates
lat = -26.2041
lon = 28.0473

url = "https://api.open-meteo.com/v1/forecast"


def fetch_weather():
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation",
        "past_days": 3,
        "forecast_days": 1,
        "timezone": "Africa/Johannesburg",
    }

    res = requests.get(url, params=params, timeout=15)
    
    #stop if request fails
    if res.status_code != 200:
        raise RuntimeError(f"Open-Meteo request failed: {res.status_code}")

    data = res.json()
    
    times = data["hourly"]["time"]
    temps = data["hourly"]["temperature_2m"]
    hum = data["hourly"]["relative_humidity_2m"]
    rain = data["hourly"]["precipitation"]

    folder = os.path.dirname(path)
    if not os.path.exists(folder):
        os.makedirs(folder)

    with open(path, "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow([
            "municipality",
            "timestamp",
            "temperature_c",
            "humidity_pct",
            "precipitation_mm"
        ])
        
        for i in range(len(times)):
            
            writer.writerow([
                "City of Johannesburg",
                times[i],
                temps[i],
                hum[i],
                rain[i]
            ])

    print("saved weather data to:", path)


if __name__ == "__main__":
    try:
        fetch_weather()
    except Exception as e:
         print("something went wrong:", e)
