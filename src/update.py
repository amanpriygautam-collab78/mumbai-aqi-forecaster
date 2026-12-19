"""One update cycle (meant to run every hour):
  1. fetch fresh live data           (live.py)
  2. make + save forecasts for all 6 stations   -> data/monitor/forecast_log.csv
  3. save the real readings we've seen          -> data/monitor/actuals.csv
  4. compare past forecasts with reality        -> data/monitor/accuracy.csv
Run from the project folder:  python src/update.py"""
from pathlib import Path

import pandas as pd

import live
from features import clean_pm
from forecast import BUNDLE, make_forecast

ROOT = Path(__file__).resolve().parent.parent
MON = ROOT / "data" / "monitor"
LOG, ACTUALS, ACCURACY = MON / "forecast_log.csv", MON / "actuals.csv", MON / "accuracy.csv"


def append(path, new, keys):
    """Add new rows to a CSV, keeping only one row per key (no duplicates)."""
    if path.exists():
        new = pd.concat([pd.read_csv(path), new], ignore_index=True)
    new = new.drop_duplicates(subset=keys, keep="last")
    new.to_csv(path, index=False)
    return new


def log_forecasts():
    made_at = pd.Timestamp.now(tz="UTC").floor("min").isoformat()
    rows = []
    for station in BUNDLE["stations"]:
        try:
            fc = make_forecast(station)
        except ValueError as e:
            print(f"  {station}: no forecast ({e})")
            continue
        for f in fc["forecast"]:
            rows.append({"made_at": made_at, "station": station, "as_of": fc["as_of"],
                         "horizon_h": f["horizon_h"], "target_time": f["time"],
                         "pm25": f["pm25"], "low": f["low"], "high": f["high"]})
    # same station + same starting reading + same horizon = same forecast, keep it once
    return append(LOG, pd.DataFrame(rows), ["station", "as_of", "horizon_h"])


def save_actuals():
    pm = clean_pm(pd.read_csv(ROOT / "data" / "live" / "pm25_recent.csv"))
    pm["time"] = pm["time"].map(lambda t: t.isoformat())
    return append(ACTUALS, pm, ["station", "time"])


def score(log, actuals):
    both = log.merge(actuals.rename(columns={"time": "target_time", "pm25": "actual"}),
                     on=["station", "target_time"], how="inner")
    if both.empty:
        print("  no forecasts have come due yet: check back in a few hours")
        return
    both["error"] = (both["actual"] - both["pm25"]).abs()
    both["inside"] = (both["actual"] >= both["low"]) & (both["actual"] <= both["high"])
    acc = both.groupby("horizon_h").agg(forecasts_checked=("error", "size"),
                                        mae=("error", "mean"), inside_range=("inside", "mean")).round(2)
    acc.to_csv(ACCURACY)
    print(acc.to_string())


if __name__ == "__main__":
    MON.mkdir(parents=True, exist_ok=True)
    print("1) Fetching live data...")
    live.main()
    print("2) Logging forecasts...")
    log = log_forecasts()
    print(f"   forecast log now has {len(log)} rows")
    print("3) Saving actual readings...")
    actuals = save_actuals()
    print("4) Live accuracy so far:")
    score(log, actuals)
