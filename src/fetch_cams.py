import os, time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
OPENAQ_HEADERS = {"X-API-Key": os.getenv("OPENAQ_API_KEY")}
CAMS_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

def get_coordinates(location_id):
    url = f"https://api.openaq.org/v3/locations/{location_id}"
    r = requests.get(url, headers=OPENAQ_HEADERS)
    r.raise_for_status()
    c = r.json()["results"][0]["coordinates"]
    return c["latitude"], c["longitude"]

def fetch_cams(lat, lon, start, end):
    params = {"latitude": lat, "longitude": lon, "start_date": start,
              "end_date": end, "hourly": "pm2_5", "timezone": "UTC"}
    r = requests.get(CAMS_URL, params=params)
    r.raise_for_status()
    return pd.DataFrame(r.json()["hourly"])

stations = pd.read_csv("data/raw/chosen_stations.csv")
all_cams = []
for _, st in stations.iterrows():
    lat, lon = get_coordinates(st["location_id"])
    print("CAMS for", st["station"])
    c = fetch_cams(lat, lon, "2024-12-01", "2026-11-30")
    c["station"] = st["station"]
    all_cams.append(c)
    time.sleep(1)

cams = pd.concat(all_cams, ignore_index=True)
cams.to_csv("data/raw/cams_hourly.csv", index=False)
print(len(cams), "rows saved")
print(cams.head())