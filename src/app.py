"""Streamlit website: shows the 72-hour PM2.5 forecast from our API."""
import altair as alt
import pandas as pd
import requests
import streamlit as st

API = "http://localhost:8000"

# India's air quality bands for PM2.5 (µg/m³)
BANDS = [(30, "Good", "#15803D"), (60, "Satisfactory", "#65A30D"), (90, "Moderate", "#CA8A04"),
         (120, "Poor", "#EA580C"), (250, "Very Poor", "#DC2626"), (10_000, "Severe", "#7F1D1D")]


def band(value):
    if value is None:
        return "No data", "#64748B"
    for limit, name, color in BANDS:
        if value <= limit:
            return name, color


st.set_page_config(page_title="Mumbai Air Forecast", page_icon="🌫️", layout="centered")
st.title("Mumbai Air Forecast")
st.caption("Live PM2.5 forecast for the next 72 hours, for 6 stations across Mumbai")

try:
    stations = requests.get(f"{API}/stations", timeout=10).json()
except requests.exceptions.ConnectionError:
    st.error("Can't reach the API. Start it first: `cd src && uvicorn api:app --reload`")
    st.stop()

short = {s: s.split(",")[0] for s in stations}          # "Kurla, Mumbai - MPCB" -> "Kurla"
station = st.selectbox("Station", stations, format_func=lambda s: short[s],
                       index=stations.index(next((s for s in stations if s.startswith("Kurla")), stations[0])))

r = requests.get(f"{API}/forecast", params={"station": station}, timeout=30)
if r.status_code != 200:
    st.error(r.json().get("detail", "Something went wrong"))
    st.stop()
data = r.json()

fc = pd.DataFrame(data["forecast"])
fc["time"] = pd.to_datetime(fc["time"]).dt.tz_convert("Asia/Kolkata")
as_of = pd.Timestamp(data["as_of"]).tz_convert("Asia/Kolkata")

# --- Right now ---
now_val = data["pm25_now"]
name, color = band(now_val)
c1, c2 = st.columns([1, 2])
c1.metric("PM2.5 right now", f"{now_val} µg/m³" if now_val is not None else "—")
c2.markdown(f"<div style='margin-top:28px;font-size:22px;font-weight:700;color:{color}'>{name}</div>"
            f"<div style='color:#475569'>last reading {as_of:%a %d %b, %I:%M %p} IST "
            f"({data['data_age_hours']:.0f} h ago)</div>", unsafe_allow_html=True)
if data["data_age_hours"] > 6:
    st.warning("This station hasn't reported for a while, so the forecast starts from older data.")

# --- Chart: likely range (band) + best guess (line) + what actually happened (dots) ---
st.subheader("Next 72 hours")
base = alt.Chart(fc).encode(x=alt.X("time:T", title=None, axis=alt.Axis(format="%a %I %p")))
band_layer = base.mark_area(opacity=0.25, color="#0F5E66").encode(
    y=alt.Y("low:Q", title="PM2.5 (µg/m³)"), y2="high:Q")
line_layer = base.mark_line(point=True, color="#0F5E66", strokeWidth=3).encode(
    y="pm25:Q", tooltip=[alt.Tooltip("time:T", format="%a %d %b %I %p"), "pm25", "low", "high", "actual"])
st.altair_chart(band_layer + line_layer, width="stretch")
st.caption("Line = best guess · shaded = likely range (about 8 in 10 times)")

# --- Cards ---
st.subheader("At a glance")
cols = st.columns(3)
for col, h, label in zip(cols, [6, 24, 72], ["In 6 hours", "In 24 hours", "In 3 days"]):
    row = fc[fc["horizon_h"] == h].iloc[0]
    n, c = band(row["pm25"])
    col.markdown(f"**{label}**  \n<span style='font-size:28px;font-weight:700'>{row['pm25']:.0f}</span>  \n"
                 f"<span style='color:{c};font-weight:600'>{n}</span>  \n"
                 f"<span style='color:#475569'>likely {row['low']:.0f}–{row['high']:.0f}</span>",
                 unsafe_allow_html=True)

with st.expander("Show the numbers"):
    st.dataframe(fc.assign(time=fc["time"].dt.strftime("%a %d %b %I:%M %p")), hide_index=True)

with st.expander("How accurate has it been? (live check)"):
    acc = requests.get(f"{API}/accuracy", timeout=10).json()
    if not acc:
        st.write("No forecasts have come due yet. Run `python src/update.py` every hour and check back.")
    else:
        acc = pd.DataFrame(acc).rename(columns={"horizon_h": "hours ahead", "forecasts_checked": "checked",
                                                 "mae": "avg error (µg/m³)", "inside_range": "inside range"})
        st.dataframe(acc, hide_index=True)
        st.caption("avg error = how far off the best guess was on average · inside range = share of real values inside the shaded band (aim: about 0.8)")
