import os, time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
OPENAQ_HEADERS = {"X-API-Key": os.getenv("OPENAQ_API_KEY")}
WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m,surface_pressure,cloud_cover"

def get_coordinates(location_id):
    url = f"https://api.openaq.org/v3/locations/{location_id}"
    r = requests.get(url, headers=OPENAQ_HEADERS)
    r.raise_for_status()
    c = r.json()["results"][0]["coordinates"]
    return c["latitude"], c["longitude"]

def fetch_weather(lat, lon, start, end):
    params = {"latitude": lat, "longitude": lon, "start_date": start,
              "end_date": end, "hourly": VARIABLES, "timezone": "UTC"}
    r = requests.get(WEATHER_URL, params=params)
    r.raise_for_status()
    return pd.DataFrame(r.json()["hourly"])

stations = pd.read_csv("data/raw/chosen_stations.csv")
all_weather = []
for _, st in stations.iterrows():
    lat, lon = get_coordinates(st["location_id"])
    print("Weather for", st["station"], lat, lon)
    w = fetch_weather(lat, lon, "2024-12-01", "2026-11-30")
    w["station"] = st["station"]
    all_weather.append(w)
    time.sleep(1)

weather = pd.concat(all_weather, ignore_index=True)
weather.to_csv("data/raw/weather_hourly.csv", index=False)
print(len(weather), "rows saved")
print(weather.head())