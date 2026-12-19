"""Make a live 72-hour PM2.5 forecast for one station from the data in data/live/."""
from pathlib import Path

import joblib
import math
import numpy as np
import pandas as pd

from features import TARGET_COLS, NOW_COLS, build_table

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "data" / "live"
BUNDLE = joblib.load(ROOT / "models" / "lgbm_v2.joblib")
_cache = {"stamp": None, "table": None}


def clean(x):
    return None if x is None or pd.isna(x) else round(float(x), 1)


def live_table():
    """Build the feature table from data/live, re-building only when live.py has saved new files."""
    files = [LIVE / "pm25_recent.csv", LIVE / "weather_forecast.csv", LIVE / "cams_forecast.csv"]
    if not all(f.exists() for f in files):
        raise ValueError("no live data yet: run  python src/live.py  first")
    stamp = max(f.stat().st_mtime for f in files)
    if stamp != _cache["stamp"]:
        _cache["table"] = build_table(*(pd.read_csv(f) for f in files))
        _cache["stamp"] = stamp
    return _cache["table"]


def make_forecast(station, as_of=None):
    if station not in BUNDLE["stations"]:
        raise ValueError(f"unknown station: {station}")
    df = live_table()
    s = df[df["station"] == station].set_index("time")
    now_utc = pd.Timestamp.now(tz="UTC")

    if as_of is None:      # latest hour with a real reading
        readings = s[s["pm25"].notna() & (s.index <= now_utc)]
        if readings.empty:
            raise ValueError("no recent PM2.5 readings for this station")
        as_of = readings.index.max()
    else:
        as_of = pd.Timestamp(as_of)
        as_of = as_of.tz_localize("UTC") if as_of.tzinfo is None else as_of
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
        base = next((v for v in [row["pm25_now"], row["roll_mean_3"], row["same_hour_last_day"]] if pd.notna(v)), None)
        if base is None:
            raise ValueError("no recent readings for this station")
        row["base"], row["station"] = base, station

        X = pd.DataFrame([row])[BUNDLE["features"]]
        X["station"] = pd.Categorical(X["station"], categories=BUNDLE["stations"])
        pred = base + BUNDLE["models"][h].predict(X)[0]
        low = base + BUNDLE["q_models"][(h, 0.1)].predict(X)[0] - BUNDLE["margins"][h]
        high = base + BUNDLE["q_models"][(h, 0.9)].predict(X)[0] + BUNDLE["margins"][h]
        out.append({"horizon_h": h, "time": t.isoformat(), "pm25": clean(pred),
                    "low": clean(max(0.0, min(low, pred))), "high": clean(max(high, pred)),
                    "actual": clean(fut["pm25"]) if fut is not None else None})

    return {"station": station, "as_of": as_of.isoformat(), "pm25_now": clean(now["pm25"]),
            "data_age_hours": round((now_utc - as_of).total_seconds() / 3600, 1), "forecast": out}


if __name__ == "__main__":
    from pprint import pprint
    pprint(make_forecast(BUNDLE["stations"][0]))
