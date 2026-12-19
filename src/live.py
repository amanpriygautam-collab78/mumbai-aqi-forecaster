"""Fetch the latest data for every station and save it in data/live/:
  - PM2.5 for the last 4 days (OpenAQ)
  - weather for the last 4 days + next 4 days (Open-Meteo forecast)
  - CAMS PM2.5 for the last 4 days + next 4 days (Open-Meteo air quality)
Run from the project folder:  python src/live.py"""
import os
import time
from pathlib import Path

import pandas as pd
import requests

from features import WEATHER_COLS

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "data" / "live"
DAYS_BACK = 4


def api_key():
    key = os.environ.get("OPENAQ_API_KEY")
    if not key and (ROOT / ".env").exists():                 # read it from .env
        for line in (ROOT / ".env").read_text().splitlines():
            if line.strip().startswith("OPENAQ_API_KEY"):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        raise SystemExit("OPENAQ_API_KEY not found in environment or .env")
    return key


def get(url, **kw):
    """Download JSON, trying up to 3 times (internet hiccups happen)."""
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=60, **kw)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def fetch_pm(sensor_id, key, start, end):
    data = get(f"https://api.openaq.org/v3/sensors/{sensor_id}/hours", headers={"X-API-Key": key},
               params={"datetime_from": start.isoformat(), "datetime_to": end.isoformat(), "limit": 1000})
    return pd.DataFrame([{"time": r["period"]["datetimeFrom"]["utc"], "pm25": r["value"]}
                         for r in data["results"]], columns=["time", "pm25"])


def coords(location_id, key):
    c = get(f"https://api.openaq.org/v3/locations/{location_id}", headers={"X-API-Key": key})["results"][0]["coordinates"]
    return c["latitude"], c["longitude"]


def fetch_open_meteo(url, lat, lon, variables):
    data = get(url, params={"latitude": lat, "longitude": lon, "hourly": ",".join(variables),
                            "past_days": DAYS_BACK, "forecast_days": 4, "timezone": "GMT"})
    return pd.DataFrame(data["hourly"])


def main():
    key = api_key()
    stations = pd.read_csv(ROOT / "data" / "raw" / "chosen_stations.csv")
    end = pd.Timestamp.now(tz="UTC").floor("h")
    start = end - pd.Timedelta(days=DAYS_BACK)
    pm_all, weather_all, cams_all = [], [], []

    for _, st in stations.iterrows():
        name = st["station"]
        try:
            pm = fetch_pm(st["sensor_id"], key, start, end).assign(station=name)
            lat, lon = coords(st["location_id"], key)
            weather = fetch_open_meteo("https://api.open-meteo.com/v1/forecast", lat, lon, WEATHER_COLS).assign(station=name)
            cams = fetch_open_meteo("https://air-quality-api.open-meteo.com/v1/air-quality", lat, lon, ["pm2_5"]).assign(station=name)
        except requests.RequestException as e:
            print(f"{name:<45} SKIPPED (network error: {type(e).__name__})")
            continue
        pm_all.append(pm)
        weather_all.append(weather)
        cams_all.append(cams)
        latest = pm["time"].max() if len(pm) else "no readings"
        print(f"{name:<45} PM rows {len(pm):>3}, latest {latest}, weather until {weather['time'].max()}")

    LIVE.mkdir(parents=True, exist_ok=True)
    pd.concat(pm_all)[["station", "time", "pm25"]].to_csv(LIVE / "pm25_recent.csv", index=False)
    pd.concat(weather_all).to_csv(LIVE / "weather_forecast.csv", index=False)
    pd.concat(cams_all).to_csv(LIVE / "cams_forecast.csv", index=False)
    print(f"Saved live data to {LIVE} at {pd.Timestamp.now(tz='Asia/Kolkata'):%d %b %H:%M} IST")


if __name__ == "__main__":
    main()
