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
