import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
HEADERS = {"X-API-Key": os.getenv("OPENAQ_API_KEY")}

def fetch_hours(sensor_id, date_from, date_to):
    # TODO 1: build the URL for this sensor's hourly data.
    #         Hint: f"https://...{sensor_id}..." puts the variable inside the text
    url = f"https://api.openaq.org/v3/sensors/{sensor_id}/hours"
    params = {"datetime_from": date_from, "datetime_to": date_to, "limit": 1000}
    response = requests.get(url, params=params, headers=HEADERS)
    response.raise_for_status()

    rows = []
    for r in response.json()["results"]:
        rows.append({
            "time": r["period"]["datetimeFrom"]["utc"],
            "pm25": r["value"],
        })
    return pd.DataFrame(rows)

import time

stations = pd.read_csv("data/raw/chosen_stations.csv")
months = pd.date_range("2024-12-01", "2026-12-01", freq="MS")   # first day of each month

all_data = []
for _, st in stations.iterrows():                 # one station at a time
    for start, end in zip(months[:-1], months[1:]):   # one month at a time
        print("Downloading", st["station"], start.date())
        df = fetch_hours(st["sensor_id"], str(start.date()), str(end.date()))
        df["station"] = st["station"]
        all_data.append(df)
        time.sleep(1)   # be polite: OpenAQ allows about 60 requests per minute

# TODO 2: glue all the small tables into one big table with pd.concat(...)
full = pd.concat(all_data, ignore_index=True)
full.to_csv("data/raw/pm25_hourly.csv", index=False)
print(len(full), "rows saved")