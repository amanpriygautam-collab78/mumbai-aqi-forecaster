"""Streamlit website: shows the live 72-hour PM2.5 forecast from our API."""
from pathlib import Path

import altair as alt
import pandas as pd
import requests
import streamlit as st

from background import skyline_css
from godec_logo import GODEC_SVG
from i18n import BAND_TEXT, LANGS, chart_day_expr, hour_day, station_name, tr, when

API = "http://localhost:8000"
# Online version: the hourly GitHub job publishes all forecasts as one JSON file on GitHub Pages.
# Put your Pages address here (ending in /api). Leave it empty to use the local API instead.
DATA_URL = "https://amanpriygautam-collab78.github.io/mumbai-aqi-forecaster/api"

# India's air quality bands for PM2.5 (µg/m³): upper limit and colour. Names and advice are in i18n.py.
BANDS = [(30, "#22C55E"), (60, "#A3E635"), (90, "#FACC15"), (120, "#FB923C"), (250, "#F87171"), (10_000, "#E11D48")]
lang = "en"   # changed by the language buttons further down


def band(value):
    if value is None or pd.isna(value):
        return tr("no_data", lang), "#94A3B8", ""
    for i, (limit, color) in enumerate(BANDS):
        if value <= limit:
            name, advice = BAND_TEXT[lang][i]
            return name, color, advice


@st.cache_data(ttl=600)          # download all.json at most once every 10 minutes
def load_all():
    r = requests.get(f"{DATA_URL}/all.json", timeout=30)
    r.raise_for_status()
    return r.json()


def get(path, **params):
    """Answer like the API does: from GitHub Pages if DATA_URL is set, otherwise from the local API."""
    if DATA_URL:
        data = load_all()
        if path == "/stations":
            return data["stations"]
        if path == "/accuracy":
            return data["accuracy"]
        if path == "/forecast":
            fc = data["forecasts"].get(params["station"])
            if fc is None:
                raise requests.HTTPError(f"no forecast for {params['station']}")
            return fc
    r = requests.get(f"{API}{path}", params=params, timeout=30)
    r.raise_for_status()
    return r.json()


st.set_page_config(page_title="Mumbai Air", page_icon="🌫️", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, p, div { font-family: 'Inter', 'Noto Sans Devanagari', system-ui, sans-serif; }
h1, h2, h3, .big { font-family: 'Space Grotesk', 'Noto Sans Devanagari', sans-serif !important; letter-spacing: -0.01em; }
.stApp, .stMarkdown { color: #E5E7EB; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.2rem; max-width: 1320px; padding-left: 2.5rem; padding-right: 2.5rem; }
/* "glass" panels: dark and see-through, with a blur so the skyline behind never fights the text */
.glass, .topbar, .card, .mini, .scard, .section {
  background: rgba(8,13,28,0.50); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  border: 1px solid rgba(255,255,255,0.08); }
.topbar { display:flex; justify-content:space-between; align-items:center; padding: 14px 22px; border-radius: 18px; margin: 8px 0 22px; }
.live { display:inline-flex; align-items:center; gap:8px; font-size:13px; color:#FCD34D; background:rgba(251,191,36,0.12);
        padding:6px 12px; border-radius:999px; font-weight:600; }
.livedot { width:8px; height:8px; border-radius:999px; background:#FBBF24; box-shadow: 0 0 10px #FBBF24; animation: blink 2s infinite; }
@keyframes blink { 50% { opacity: .35 } }
.grid3s { display:grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 14px; }
.scard { border-radius:18px; padding:18px 20px; display:flex; gap:16px; align-items:center; }
.section { display:inline-block; font-family:"Space Grotesk","Noto Sans Devanagari",sans-serif; font-size:22px; font-weight:600; margin: 26px 0 12px;
           padding: 4px 14px; border-radius: 12px; }
@media (max-width: 900px) { .grid3s, .grid3 { grid-template-columns: 1fr; } }
.card { border-radius: 20px; padding: 22px 24px; margin-bottom: 14px; }
.muted { color: #94A3B8; font-size: 14px; }
.label { color: #94A3B8; font-size: 13px; margin-bottom: 2px; }
.pill { display: inline-block; font-weight: 600; font-size: 14px; padding: 6px 14px; border-radius: 999px; }
.scale { height: 8px; border-radius: 999px; position: relative; margin: 18px 0 14px;
         background: linear-gradient(90deg,#22C55E 0%,#A3E635 12%,#FACC15 24%,#FB923C 36%,#F87171 48%,#E11D48 100%); }
.dot { position: absolute; top: -6px; width: 20px; height: 20px; border-radius: 999px; background: #0B1224;
       border: 3px solid #FFFFFF; box-sizing: border-box; transform: translateX(-50%); box-shadow: 0 0 12px rgba(255,255,255,0.5); }
.grid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }
.mini { border-radius: 16px; padding: 14px 16px; }
.badge { width: 46px; height: 46px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
         font-family: 'Space Grotesk', 'Noto Sans Devanagari', sans-serif; font-weight: 700; font-size: 18px; flex-shrink: 0; }
.note { background: rgba(251,191,36,0.10); border: 1px solid rgba(251,191,36,0.25); color: #FDE68A; border-radius: 16px;
        padding: 14px 16px; font-size: 14px; margin-bottom: 14px; backdrop-filter: blur(6px); }
.note b { color: #FFFFFF; }
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] { border-radius: 0 0 20px 20px; overflow: hidden; }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
.accgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; }
.acc { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 14px; }
.bar { height: 6px; border-radius: 999px; background: rgba(255,255,255,0.10); overflow: hidden; }
.bar div { height: 100%; border-radius: 999px; background: #FBBF24; }
[data-testid="stButtonGroup"] button { backdrop-filter: blur(6px); }
.hero { height: 400px; display: flex; align-items: flex-end; padding-bottom: 28px; }
.hero-text { max-width: 330px; text-shadow: 0 2px 16px rgba(0,0,0,0.8); }
.hero-title { font-family: 'Space Grotesk', 'Noto Sans Devanagari', sans-serif; font-size: 40px; font-weight: 700; line-height: 1.1; color: #FFFFFF; }
.hero-sub { margin-top: 10px; font-size: 15px; color: #E2E8F0; }
@media (max-width: 900px) { .hero { height: 260px; } .hero-title { font-size: 30px; } }
.godec svg{height:32px;width:auto;display:block;margin:12px 0}
</style>
""", unsafe_allow_html=True)

# ---------- background ----------
# 1st choice: a real looping video at src/static/mumbai.mp4 (served by Streamlit, see config.toml)
# 2nd choice: a real photo at src/static/mumbai.jpg (slow zoom so it feels alive)
# Otherwise: the drawn night skyline from background.py
STATIC = Path(__file__).parent / "static"
DARK_LAYER = "linear-gradient(180deg, rgba(3,6,15,0.45) 0%, rgba(3,6,15,0.60) 50%, rgba(3,6,15,0.80) 100%)"
if (STATIC / "mumbai.mp4").exists():
    st.markdown(f"""
<style>
.stApp {{ background: transparent; }}
#bg-video {{ position: fixed; inset: 0; width: 100vw; height: 100vh; object-fit: cover; z-index: -2; }}
#bg-shade {{ position: fixed; inset: 0; background: {DARK_LAYER}; z-index: -1; }}
</style>
<video id="bg-video" autoplay muted loop playsinline src="app/static/mumbai.mp4"></video>
<div id="bg-shade"></div>
""", unsafe_allow_html=True)
elif (STATIC / "mumbai.jpg").exists():
    st.markdown(f"""
<style>
.stApp {{ background: transparent; }}
#bg-photo {{ position: fixed; inset: -3%; background: url("app/static/mumbai.jpg") 70% center / cover;
            z-index: -2; animation: drift 40s ease-in-out infinite alternate; }}
@keyframes drift {{ from {{ transform: scale(1.0) }} to {{ transform: scale(1.05) }} }}
#bg-shade {{ position: fixed; inset: 0; z-index: -1;
            background: linear-gradient(180deg, rgba(3,6,15,0.10) 0%, rgba(3,6,15,0.30) 55%, rgba(3,6,15,0.65) 100%); }}
</style>
<div id="bg-photo"></div><div id="bg-shade"></div>
""", unsafe_allow_html=True)
else:
    st.markdown(f"<style>{skyline_css()}</style>", unsafe_allow_html=True)

# ---------- data ----------
try:
    stations = get("/stations")
except requests.exceptions.ConnectionError:
    st.error("Can't reach the API. Start it first: `cd src && uvicorn api:app --reload`")
    st.stop()

# ---------- Godec logo (top left) + language buttons (top right) ----------
logo_col, _, lang_col = st.columns([1, 2, 1], vertical_alignment="center")
with logo_col:
    # color = the logo's handle and letters (white on our dark background)
    st.markdown(f'<div class="godec" style="color:#FFFFFF">{GODEC_SVG}</div>', unsafe_allow_html=True)
with lang_col:
    choice = st.segmented_control("Language", list(LANGS), default="English", key="lang_choice",
                                  label_visibility="collapsed") or "English"
lang = LANGS[choice]

short = {s: station_name(s.split(",")[0].replace("Chakala-Andheri East", "Andheri East"), lang) for s in stations}
all_fc = {}
for s in stations:
    try:
        all_fc[s] = get("/forecast", station=s)
    except requests.HTTPError:
        all_fc[s] = None
latest = max((pd.Timestamp(d["as_of"]) for d in all_fc.values() if d), default=None)

# ---------- top bar ----------
updated = tr("latest", lang, t=when(latest.tz_convert("Asia/Kolkata"), lang)) if latest is not None else ""
st.markdown(f"""
<div class="topbar">
  <div style="display:flex;align-items:baseline;gap:14px">
    <span style="font-family:'Space Grotesk','Noto Sans Devanagari',sans-serif;font-size:28px;font-weight:700">{tr("title", lang)}</span>
    <span class="muted">{tr("tagline", lang)}</span>
  </div>
  <div style="display:flex;align-items:center;gap:14px">
    <span class="muted" style="font-size:13px">{updated}</span>
    <span class="live"><span class="livedot"></span>{tr("live", lang)}</span>
  </div>
</div>""", unsafe_allow_html=True)

# ---------- hero: an open space so the Gateway of India in the background is visible ----------
st.markdown(f"""
<div class="hero">
  <div class="hero-text">
    <div class="hero-title">{tr("hero_title", lang)}</div>
    <div class="hero-sub">{tr("hero_sub", lang)}</div>
  </div>
</div>""", unsafe_allow_html=True)

default = next((s for s in stations if s.startswith("Kurla")), stations[0])
left, right = st.columns([5, 7], gap="large")
with left:   # station buttons sit at the top of the left column, so the chart on the right starts at the same height
    # pills wrap onto a second line when there isn't room, so every station stays easy to click
    station = st.pills("Station", stations, default=default, format_func=lambda s: short[s],
                       label_visibility="collapsed") or default
data = all_fc[station]
if data is None:
    st.error(tr("no_readings", lang, s=short[station]))
    st.stop()

fc = pd.DataFrame(data["forecast"])
fc["time"] = pd.to_datetime(fc["time"]).dt.tz_convert("Asia/Kolkata")
as_of = pd.Timestamp(data["as_of"]).tz_convert("Asia/Kolkata")
now_val = data["pm25_now"]
name, color, advice = band(now_val)
pos = min(max((now_val or 0) / 250 * 100, 2), 98)

# ---------- left: right now + cards ----------
with left:
    st.markdown(f"""
<div class="card">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px">
    <div>
      <div class="label">{tr("pm_at", lang, s=short[station], t=when(as_of, lang))}</div>
      <div><span class="big" style="font-size:72px;font-weight:700;line-height:1.05">{now_val if now_val is not None else "—"}</span>
           <span class="muted" style="font-size:16px"> µg/m³</span></div>
    </div>
    <span class="pill" style="background:{color}22;color:{color};border:1px solid {color}55">{name}</span>
  </div>
  <div class="scale"><div class="dot" style="left:{pos}%"></div></div>
  <div style="position:relative;height:16px;font-size:11px;color:#94A3B8;margin:-6px 0 12px">
    <span style="position:absolute;left:0">0</span><span style="position:absolute;left:24%;transform:translateX(-50%)">60</span>
    <span style="position:absolute;left:48%;transform:translateX(-50%)">120</span><span style="position:absolute;right:0">250+</span></div>
  <div style="font-size:15px;color:#CBD5E1">{advice}</div>
</div>""", unsafe_allow_html=True)
    if data["data_age_hours"] > 6:
        st.warning(tr("stale", lang, s=short[station], h=f"{data['data_age_hours']:.0f}"))

    cards = ""
    for h, label in [(6, tr("in6", lang)), (24, tr("tomorrow", lang)), (72, tr("in3d", lang))]:
        r = fc[fc["horizon_h"] == h].iloc[0]
        n, c, _ = band(r["pm25"])
        cards += (f"<div class='mini'><div class='label'>{label}</div>"
                  f"<div class='big' style='font-size:28px;font-weight:700'>{r['pm25']:.0f}</div>"
                  f"<div style='color:{c};font-weight:600;font-size:14px'>{n}</div>"
                  f"<div class='label' style='margin-top:4px'>{tr('likely', lang, a=f"{r['low']:.0f}", b=f"{r['high']:.0f}")}</div></div>")
    st.markdown(f"<div class='grid3'>{cards}</div>", unsafe_allow_html=True)

    nxt = fc[fc["horizon_h"] <= 24]
    hi, lo = nxt.loc[nxt["pm25"].idxmax()], nxt.loc[nxt["pm25"].idxmin()]
    ref = now_val or 0
    if hi["pm25"] > ref + 5:
        msg = tr("trend_rise", lang, s=short[station], v=f"{hi['pm25']:.0f}", t=hour_day(hi["time"], lang))
    elif lo["pm25"] < ref - 5:
        msg = tr("trend_down", lang, s=short[station], v=f"{lo['pm25']:.0f}", t=hour_day(lo["time"], lang))
    else:
        msg = tr("trend_same", lang, s=short[station], v=f"{nxt['pm25'].mean():.0f}")
    st.markdown(f"<div class='note'>{msg}</div>", unsafe_allow_html=True)

# ---------- right: chart ----------
with right:
    start = pd.DataFrame([{"horizon_h": 0, "time": as_of, "pm25": now_val, "low": now_val, "high": now_val}])
    fc_chart = pd.concat([start, fc], ignore_index=True) if now_val is not None else fc
    axis = alt.Axis(labelExpr=chart_day_expr(lang), labelColor="#94A3B8", tickColor="#334155", domainColor="#334155", grid=False)
    base = alt.Chart(fc_chart).encode(x=alt.X("time:T", title=None, axis=axis))
    area = base.mark_area(opacity=0.22, color="#FBBF24", interpolate="monotone").encode(
        y=alt.Y("low:Q", title="PM2.5 (µg/m³)", axis=alt.Axis(labelColor="#94A3B8", titleColor="#94A3B8",
                                                              gridColor="#1E293B", domain=False, tickCount=5)),
        y2="high:Q")
    line = base.mark_line(color="#FBBF24", strokeWidth=3, interpolate="monotone").encode(y="pm25:Q")
    dots = base.mark_circle(size=70, color="#FDE68A").encode(
        y="pm25:Q", tooltip=[alt.Tooltip("time:T", title=tr("tt_time", lang), format="%d/%m, %I %p"),
                             alt.Tooltip("pm25:Q", title=tr("tt_best", lang)), alt.Tooltip("low:Q", title=tr("tt_low", lang)),
                             alt.Tooltip("high:Q", title=tr("tt_high", lang))])
    st.markdown(f"<div class='card' style='margin-bottom:0;border-radius:20px 20px 0 0;padding-bottom:4px'>"
                f"<div style='font-family:Space Grotesk,Noto Sans Devanagari,sans-serif;font-size:20px;font-weight:600'>{tr('chart_title', lang, s=short[station])}</div>"
                f"<div class='muted'>{tr('chart_sub', lang)}</div></div>",
                unsafe_allow_html=True)
    chart = (area + line + dots).properties(height=330, background="rgba(8,13,28,0.50)").configure_view(strokeWidth=0)
    st.altair_chart(chart, width="stretch")

# ---------- all stations ----------
st.markdown(f"<div class='section'>{tr('all_stations', lang)}</div>", unsafe_allow_html=True)
order = sorted(stations, key=lambda s: -((all_fc[s] or {}).get("pm25_now") or -1))
html = ""
for s in order:
    d = all_fc[s]
    v = d["pm25_now"] if d else None
    tomorrow = d["forecast"][4]["pm25"] if d else None          # index 4 = 24 hours ahead
    n, c, _ = band(v)
    tn, tc, _ = band(tomorrow)
    ring = "box-shadow: 0 0 0 2px #FBBF24;" if s == station else ""
    html += (f"<div class='scard' style='{ring}'>"
             f"<div class='badge' style='background:{c}1A;color:{c}'>{'—' if v is None else round(v)}</div>"
             f"<div style='flex-grow:1'><div style='font-weight:600;font-size:16px'>{short[s]}</div>"
             f"<div style='color:{c};font-weight:600;font-size:13px'>{n}</div></div>"
             f"<div style='text-align:right'><div class='label'>{tr('tomorrow', lang)}</div>"
             f"<div style='font-weight:600;color:{tc}'>{'' if tomorrow is None else round(tomorrow)} {tn if tomorrow is not None else ''}</div></div></div>")
st.markdown(f"<div class='grid3s'>{html}</div>", unsafe_allow_html=True)

# ---------- accuracy + about ----------
st.markdown(f"<div class='section'>{tr('acc_title', lang)}</div>", unsafe_allow_html=True)
a1, a2 = st.columns([7, 5], gap="large")
with a1:
    acc = get("/accuracy")
    if not acc:
        st.markdown(f"<div class='card muted'>{tr('acc_none', lang)}</div>", unsafe_allow_html=True)
    else:
        acc = pd.DataFrame(acc).sort_values("horizon_h")
        total = int(acc["forecasts_checked"].sum())
        cards = ""
        for _, r in acc.iterrows():
            h = int(r["horizon_h"])
            if h < 24:
                ahead = tr("hour1", lang) if h == 1 else tr("hours", lang, h=h)
            else:
                ahead = tr("day1", lang) if h == 24 else tr("days", lang, d=h // 24)
            hits = round(r["inside_range"] * 10)                  # e.g. 0.62 -> 6 out of 10
            pct = r["inside_range"] * 100
            cards += (f"<div class='acc'><div class='label'>{ahead}</div>"
                      f"<div class='big' style='font-size:30px;font-weight:700'>±{r['mae']:.0f}"
                      f"<span class='muted' style='font-size:13px;font-weight:400'> µg/m³</span></div>"
                      f"<div class='muted' style='font-size:12px;margin-bottom:10px'>{tr('typical_miss', lang)}</div>"
                      f"<div class='bar'><div style='width:{pct:.0f}%'></div></div>"
                      f"<div style='font-size:13px;margin-top:6px'>{tr('inside', lang, k=hits)}</div>"
                      f"<div class='muted' style='font-size:11px;margin-top:2px'>{tr('checked', lang, n=int(r['forecasts_checked']))}</div></div>")
        st.markdown(f"""
<div class='card'>
  <div style='font-size:14px;color:#CBD5E1;margin-bottom:14px'>{tr('acc_intro', lang, n=total)}</div>
  <div class='accgrid'>{cards}</div>
</div>""", unsafe_allow_html=True)
with a2:
    st.markdown(f"<div class='card' style='font-size:14px;color:#CBD5E1'>{tr('how', lang)}<br><br>"
                f"<span class='muted' style='font-size:12px'>{tr('disclaimer', lang)}</span></div>",
                unsafe_allow_html=True)

