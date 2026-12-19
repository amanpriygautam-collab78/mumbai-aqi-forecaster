"""Web API: ask it for a station's forecast and it answers in JSON."""
from fastapi import FastAPI, HTTPException

from forecast import BUNDLE, make_forecast

app = FastAPI(title="Mumbai PM2.5 forecaster")


@app.get("/")
def home():
    return {"message": "Mumbai PM2.5 forecaster. Go to /docs to try it."}


@app.get("/stations")
def stations():
    return BUNDLE["stations"]


@app.get("/forecast")
def forecast(station: str, as_of: str | None = None):
    try:
        return make_forecast(station, as_of)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/accuracy")
def accuracy():
    """How the live forecasts have done so far (filled in by update.py)."""
    import pandas as pd
    from forecast import ROOT
    path = ROOT / "data" / "monitor" / "accuracy.csv"
    if not path.exists():
        return []
    return pd.read_csv(path).to_dict(orient="records")
