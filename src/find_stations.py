import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAQ_API_KEY")
URL = "https://api.openaq.org/v3/locations"

params = {"coordinates": "19.05,72.89", "radius": 25000, "limit": 100}

headers = {"X-API-Key": API_KEY}
response = requests.get(URL, params=params, headers=headers)
response.raise_for_status()   # stops with a clear error if the request failed
locations = response.json()["results"]

rows = []
for loc in locations:
    for sensor in loc["sensors"]:
        # TODO 2: keep only sensors whose parameter name is "pm25" or "pm10"
        #         (look in sensor["parameter"] in the JSON you saw in step 2)
        if sensor["parameter"]["name"] in ["pm25", "pm10"]:
            rows.append({
                "location_id": loc["id"],
                "station": loc["name"],
                "sensor_id": sensor["id"],
                "pollutant": sensor["parameter"]["name"],
                "first": loc["datetimeFirst"]["utc"] if loc["datetimeFirst"] else None,
                "last": loc["datetimeLast"]["utc"] if loc["datetimeLast"] else None,
            })

df = pd.DataFrame(rows)
print(df.to_string())
print(len(df), "PM sensors found")
df.to_csv("data/raw/stations.csv", index=False)