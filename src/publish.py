"""Write the latest forecasts as JSON files into site/api/, which GitHub Pages serves to the world.

This replaces the FastAPI server for the online version: instead of a server answering questions,
we pre-compute every answer once an hour and publish them as plain files.
  site/api/all.json                  everything in one file (the app and website read this)
  site/api/stations.json             same as the API's /stations
  site/api/forecast/<station>.json   same as the API's /forecast?station=...
  site/api/accuracy.json             same as the API's /accuracy
Run after update.py:  python src/publish.py"""
import json
import re

import pandas as pd

from forecast import BUNDLE, ROOT, make_forecast

SITE = ROOT / "site"
API = SITE / "api"


def slug(name):
    """'Kurla, Mumbai - MPCB' -> 'kurla-mumbai-mpcb' (safe as a file name)."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False))


def main():
    forecasts = {}
    for station in BUNDLE["stations"]:
        try:
            forecasts[station] = make_forecast(station)
            write(API / "forecast" / f"{slug(station)}.json", forecasts[station])
        except ValueError as e:
            print(f"  {station}: no forecast ({e})")
            forecasts[station] = None

    acc_file = ROOT / "data" / "monitor" / "accuracy.csv"
    # to_json -> json.loads turns numpy numbers into plain Python numbers that json can save
    accuracy = json.loads(pd.read_csv(acc_file).to_json(orient="records")) if acc_file.exists() else []

    updated = pd.Timestamp.now(tz="UTC").floor("min").isoformat()
    write(API / "stations.json", BUNDLE["stations"])
    write(API / "accuracy.json", accuracy)
    write(API / "all.json", {"updated": updated, "stations": BUNDLE["stations"],
                             "forecasts": forecasts, "accuracy": accuracy})
    (SITE / "index.html").write_text(
        "<h1>Mumbai Air: forecast data</h1><p>Updated every hour. "
        "Data: <a href='api/all.json'>api/all.json</a></p>")
    ok = sum(f is not None for f in forecasts.values())
    print(f"Published forecasts for {ok}/{len(forecasts)} stations to {API} ({updated})")


if __name__ == "__main__":
    main()
