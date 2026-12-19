"""Shared feature code: used by training (train.py) AND live forecasting (forecast.py),
so both always build features in exactly the same way."""
import math

import numpy as np
import pandas as pd

HORIZONS = [1, 3, 6, 12, 24, 48, 72]
WEATHER_COLS = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m",
                "wind_direction_10m", "surface_pressure", "cloud_cover"]
NOW_COLS = ["pm25", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12", "lag_24",
            "roll_mean_3", "roll_mean_6", "roll_mean_24"]
TARGET_COLS = ["hour", "day_of_week", "day_of_year",
               "temperature_2m", "relative_humidity_2m", "precipitation",
               "wind_speed_10m", "wind_u", "wind_v", "surface_pressure",
               "cloud_cover", "cams_pm25"]


def clean_pm(pm):
    """Same cleaning rules as Phase 2: drop >500, <=0 and stuck sensors (same value 6+ times)."""
    pm = pm.dropna(subset=["pm25"]).copy()
    pm["time"] = pd.to_datetime(pm["time"], utc=True).dt.ceil("h")      # :30 -> next full hour
    pm = pm.groupby(["station", "time"], as_index=False)["pm25"].mean()
    pm = pm.sort_values(["station", "time"]).reset_index(drop=True)
    changed = pm["pm25"] != pm.groupby("station")["pm25"].shift()
    run_len = pm.groupby(["station", changed.cumsum()])["pm25"].transform("size")
    bad = (pm["pm25"] > 500) | (pm["pm25"] <= 0) | (run_len >= 6)
    return pm[~bad]


def build_table(pm, weather, cams):
    """One row per station per hour, with PM2.5, lags, rolling means, time, weather and CAMS.
    Weather and CAMS are attached to EVERY hour (this fixes the Phase 6 'missing weather' bug)."""
    pm = clean_pm(pm)
    weather = weather.copy()
    weather["time"] = pd.to_datetime(weather["time"], utc=True)
    cams = cams.rename(columns={"pm2_5": "cams_pm25"}).copy()
    cams["time"] = pd.to_datetime(cams["time"], utc=True)

    stations = sorted(set(pm["station"]) | set(weather["station"]))
    start = pm["time"].min()
    end = max(pm["time"].max(), weather["time"].max(), cams["time"].max())
    grid = pd.MultiIndex.from_product([stations, pd.date_range(start, end, freq="h")],
                                      names=["station", "time"]).to_frame(index=False)

    df = (grid.merge(pm, on=["station", "time"], how="left")
              .merge(weather[["station", "time"] + WEATHER_COLS], on=["station", "time"], how="left")
              .merge(cams[["station", "time", "cams_pm25"]], on=["station", "time"], how="left"))
    df = df.sort_values(["station", "time"]).reset_index(drop=True)

    g = df.groupby("station")["pm25"]
    for k in [1, 2, 3, 6, 12, 24]:
        df[f"lag_{k}"] = g.shift(k)
    for w in [3, 6, 24]:
        df[f"roll_mean_{w}"] = g.transform(lambda s: s.shift(1).rolling(w, min_periods=1).mean())

    local = df["time"].dt.tz_convert("Asia/Kolkata")
    df["hour"] = local.dt.hour
    df["day_of_week"] = local.dt.day_of_week
    df["day_of_year"] = local.dt.day_of_year

    rad = np.radians(df["wind_direction_10m"])
    df["wind_u"] = -df["wind_speed_10m"] * np.sin(rad)
    df["wind_v"] = -df["wind_speed_10m"] * np.cos(rad)
    return df


def add_base(rows):
    """Starting point: reading now, else recent average, else same hour last day."""
    rows["base"] = rows["pm25_now"].fillna(rows["roll_mean_3"]).fillna(rows["same_hour_last_day"])
    return rows


def make_rows(df):
    """Training rows: features known at time t + info about hour t+h, target = PM2.5 at t+h."""
    g = df.groupby("station")
    parts = []
    for h in HORIZONS:
        part = df[["station", "time"] + NOW_COLS].copy()
        for c in TARGET_COLS:
            part[c] = g[c].shift(-h)
        part["same_hour_last_day"] = g["pm25"].shift(24 * math.ceil(h / 24) - h)
        part["target"] = g["pm25"].shift(-h)
        part["target_time"] = part["time"] + pd.Timedelta(hours=h)
        part["horizon"] = h
        parts.append(part)
    rows = pd.concat(parts, ignore_index=True).dropna(subset=["target"]).rename(columns={"pm25": "pm25_now"})
    rows = add_base(rows).dropna(subset=["base"])
    rows["delta"] = rows["target"] - rows["base"]
    rows["station"] = rows["station"].astype("category")
    return rows


FEATURES = ["station"] + ["pm25_now"] + NOW_COLS[1:] + TARGET_COLS + ["same_hour_last_day", "base"]
