"""Retrain the forecaster on ALL data with the fixed features, check it, and save lgbm_v2.joblib.
Run from the project folder:  python src/train.py   (takes ~5-10 minutes)"""
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd

from features import FEATURES, HORIZONS, build_table, make_rows

ROOT = Path(__file__).resolve().parent.parent
PARAMS = dict(n_estimators=500, learning_rate=0.05, num_leaves=31, verbose=-1)


def fit(data, objective="l1", alpha=None):
    extra = {"alpha": alpha} if alpha is not None else {}
    return lgb.LGBMRegressor(objective=objective, **PARAMS, **extra).fit(data[FEATURES], data["delta"])


def train_set(train, cal_start):
    """Best-guess model per horizon + calibrated p10/p90 models."""
    models, q_models, margins = {}, {}, {}
    fit_part, cal_part = train[train["target_time"] < cal_start], train[train["target_time"] >= cal_start]
    for h in HORIZONS:
        models[h] = fit(train[train["horizon"] == h])
        tr, c = fit_part[fit_part["horizon"] == h], cal_part[cal_part["horizon"] == h]
        lo, hi = fit(tr, "quantile", 0.1), fit(tr, "quantile", 0.9)
        miss = np.maximum(c["base"] + lo.predict(c[FEATURES]) - c["target"],
                          c["target"] - (c["base"] + hi.predict(c[FEATURES])))
        q_models[(h, 0.1)], q_models[(h, 0.9)], margins[h] = lo, hi, float(np.quantile(miss, 0.8))
        print(f"  horizon {h:>2}: trained (range margin {margins[h]:.1f})")
    return models, q_models, margins


def predict(bundle, X):
    h = int(X["horizon"].iloc[0])
    pred = X["base"] + bundle["models"][h].predict(X[FEATURES])
    low = X["base"] + bundle["q_models"][(h, 0.1)].predict(X[FEATURES]) - bundle["margins"][h]
    high = X["base"] + bundle["q_models"][(h, 0.9)].predict(X[FEATURES]) + bundle["margins"][h]
    return pred, np.minimum(low, pred).clip(lower=0), np.maximum(high, pred)


if __name__ == "__main__":
    print("1) Building feature table from raw files...")
    pm = pd.read_csv(ROOT / "data/raw/pm25_hourly.csv")
    weather = pd.read_csv(ROOT / "data/raw/weather_hourly.csv")
    cams = pd.read_csv(ROOT / "data/raw/cams_hourly.csv")
    df = build_table(pm, weather, cams)
    df.to_csv(ROOT / "data/clean/features_v2.csv", index=False)
    rows = make_rows(df)
    print(f"   table {df.shape}, training rows {rows.shape}, weather missing: {df['temperature_2m'].isna().mean():.1%}")

    print("2) Check on the test period (Jun 2026 onward), same as Phase 5...")
    train, test = rows[rows["target_time"] < "2026-06-01"], rows[rows["target_time"] >= "2026-06-01"].copy()
    check = dict(zip(["models", "q_models", "margins"], train_set(train, "2026-03-01")))
    for h in HORIZONS:
        m = test["horizon"] == h
        test.loc[m, "pred"], test.loc[m, "p10"], test.loc[m, "p90"] = predict(check, test[m])
    fair = test[test["pm25_now"].notna() & test["same_hour_last_day"].notna()].copy()
    fair["lightgbm"] = (fair["target"] - fair["pred"]).abs()
    fair["persistence"] = (fair["target"] - fair["pm25_now"]).abs()
    fair["same_hour"] = (fair["target"] - fair["same_hour_last_day"]).abs()
    fair["inside"] = (fair["target"] >= fair["p10"]) & (fair["target"] <= fair["p90"])
    cmp = (fair.groupby(["horizon", "station"], observed=True)[["persistence", "same_hour", "lightgbm", "inside"]]
               .mean().groupby("horizon").mean().round(2))
    cmp["improvement_%"] = ((1 - cmp["lightgbm"] / cmp[["persistence", "same_hour"]].min(axis=1)) * 100).round(0)
    print(cmp.to_string())

    print("3) Final training on ALL data...")
    last = rows["target_time"].max()
    models, q_models, margins = train_set(rows, last - pd.Timedelta(days=90))
    bundle = {"models": models, "q_models": q_models, "margins": margins, "features": FEATURES,
              "horizons": HORIZONS, "stations": list(rows["station"].cat.categories),
              "trained_until": str(last), "test_scores": cmp.to_dict()}
    joblib.dump(bundle, ROOT / "models/lgbm_v2.joblib")
    print("Saved models/lgbm_v2.joblib")
