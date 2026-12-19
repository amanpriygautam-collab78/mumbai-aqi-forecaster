"""Make a 72-hour PM2.5 forecast for one station using the saved LightGBM models."""
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent          # the project folder

# Load once, when the file is imported (not on every request)
BUNDLE = joblib.load(ROOT / "models" / "lgbm_v1.joblib")
FEAT = pd.read_csv(ROOT / "data" / "clean" / "features.csv", parse_dates=["time"])
FEAT = FEAT.sort_values(["station", "time"]).reset_index(drop=True)

NOW_COLS = ["pm25", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12", "lag_24",
            "roll_mean_3", "roll_mean_6", "roll_mean_24"]
TARGET_COLS = ["hour", "day_of_week", "day_of_year",
               "temperature_2m", "relative_humidity_2m", "precipitation",
               "wind_speed_10m", "wind_u", "wind_v", "surface_pressure",
               "cloud_cover", "cams_pm25"]


def clean(x):
    """Turn NaN into None so it becomes null in JSON."""
    return None if x is None or pd.isna(x) else round(float(x), 1)


def default_as_of():
    """Latest time that still has 72 hours of weather/CAMS after it in our files."""
    return FEAT["time"].max() - pd.Timedelta(hours=72)


def make_forecast(station, as_of=None):
    if station not in BUNDLE["stations"]:
        raise ValueError(f"unknown station: {station}")

    as_of = default_as_of() if as_of is None else pd.Timestamp(as_of)
    if as_of.tzinfo is None:
        as_of = as_of.tz_localize("UTC")

    s = FEAT[FEAT["station"] == station].set_index("time")
    if as_of not in s.index:
        raise ValueError(f"no data at {as_of}")
    now = s.loc[as_of]

    out = []
    for h in BUNDLE["horizons"]:
        t = as_of + pd.Timedelta(hours=h)
        fut = s.loc[t] if t in s.index else None

        row = {c: now[c] for c in NOW_COLS}
        row["pm25_now"] = row.pop("pm25")
        for c in TARGET_COLS:
            row[c] = fut[c] if fut is not None else np.nan
        back = as_of - pd.Timedelta(hours=24 * math.ceil(h / 24) - h)
        row["same_hour_last_day"] = s.loc[back, "pm25"] if back in s.index else np.nan

        base = row["pm25_now"]
        if pd.isna(base):
            base = row["roll_mean_3"]
        if pd.isna(base):
            base = row["same_hour_last_day"]
        if pd.isna(base):
            raise ValueError("no recent readings for this station at that time")
        row["base"] = base
        row["station"] = station

        X = pd.DataFrame([row])[BUNDLE["features"]]
        X["station"] = pd.Categorical(X["station"], categories=BUNDLE["stations"])

        pred = base + BUNDLE["models"][h].predict(X)[0]
        low = base + BUNDLE["q_models"][(h, 0.1)].predict(X)[0] - BUNDLE["margins"][h]
        high = base + BUNDLE["q_models"][(h, 0.9)].predict(X)[0] + BUNDLE["margins"][h]
        low, high = max(0.0, min(low, pred)), max(high, pred)

        out.append({
            "horizon_h": h,
            "time": t.isoformat(),
            "pm25": clean(pred),
            "low": clean(low),
            "high": clean(high),
            "actual": clean(fut["pm25"]) if fut is not None else None,
        })

    return {
        "station": station,
        "as_of": as_of.isoformat(),
        "pm25_now": clean(now["pm25"]),
        "forecast": out,
    }


if __name__ == "__main__":
    # quick test: python src/forecast.py
    from pprint import pprint
    pprint(make_forecast(BUNDLE["stations"][0]))
