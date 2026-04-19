"""
PAGASA Rainfall Data Fetcher
Pulls real rainfall/weather data from PAGASA API every 3 hours.
Falls back to synthetic data when API is unavailable.
"""
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
import time

# PAGASA Open Data API endpoints
PAGASA_BASE = "https://pubfiles.pagasa.dost.gov.ph/climps/json"
PAGASA_SYNOPTIC = "https://pubfiles.pagasa.dost.gov.ph/climps/json/latest_observation.json"
PAGASA_TYPHOON = "https://pubfiles.pagasa.dost.gov.ph/climps/json/tropical_cyclone_bulletin.json"
PAGASA_RAINFALL = "https://pubfiles.pagasa.dost.gov.ph/climps/json/rainfall.json"

# Station coordinates (Philippine AWS stations)
PAGASA_STATIONS = {
    "PH-LUN-019": {"name": "Manila Bay Buoy-A", "lat": 14.59, "lon": 120.98, "region": "NCR"},
    "PH-CEB-042": {"name": "Mactan Coastal Node", "lat": 10.31, "lon": 123.89, "region": "Visayas"},
    "PH-DVO-112": {"name": "Davao Gulf S-112", "lat": 7.07, "lon": 125.61, "region": "Mindanao"},
    "PH-ZAM-091": {"name": "Zamboanga West", "lat": 6.92, "lon": 122.07, "region": "Mindanao"},
    "PH-BIC-033": {"name": "Bicol Coastal AWS", "lat": 13.15, "lon": 123.74, "region": "Bicol"},
    "PH-ILO-055": {"name": "Ilocos Norte Node", "lat": 18.20, "lon": 120.59, "region": "Ilocos"},
    "PH-LEY-077": {"name": "Leyte Gulf Monitor", "lat": 11.25, "lon": 125.00, "region": "Visayas"},
    "PH-PAL-088": {"name": "Palawan West Station", "lat": 9.84, "lon": 118.74, "region": "MIMAROPA"},
}

@st.cache_data(ttl=10800)  # Cache for 3 hours
def fetch_pagasa_rainfall():
    """Fetch latest rainfall data from PAGASA. Returns DataFrame."""
    try:
        headers = {"User-Agent": "ChaosWatch-PH/1.0 (Research)", "Accept": "application/json"}
        resp = requests.get(PAGASA_RAINFALL, headers=headers, timeout=8)
        if resp.status_code == 200:
            raw = resp.json()
            return _parse_pagasa_rainfall(raw)
    except Exception as e:
        pass
    return _generate_synthetic_rainfall()


@st.cache_data(ttl=10800)
def fetch_pagasa_typhoon():
    """Fetch typhoon bulletin data from PAGASA."""
    try:
        headers = {"User-Agent": "ChaosWatch-PH/1.0", "Accept": "application/json"}
        resp = requests.get(PAGASA_TYPHOON, headers=headers, timeout=8)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return _generate_synthetic_typhoon()


@st.cache_data(ttl=10800)
def fetch_pagasa_observations():
    """Fetch synoptic observations from PAGASA AWS stations."""
    try:
        headers = {"User-Agent": "ChaosWatch-PH/1.0", "Accept": "application/json"}
        resp = requests.get(PAGASA_SYNOPTIC, headers=headers, timeout=8)
        if resp.status_code == 200:
            raw = resp.json()
            return _parse_observations(raw)
    except Exception:
        pass
    return _generate_synthetic_observations()


def _parse_pagasa_rainfall(raw):
    rows = []
    try:
        items = raw.get("data", raw) if isinstance(raw, dict) else raw
        for item in items[:20]:
            rows.append({
                "station_id": item.get("station_id", "PH-XXX"),
                "station_name": item.get("name", "Unknown"),
                "lat": float(item.get("latitude", 12.0)),
                "lon": float(item.get("longitude", 122.0)),
                "rainfall_mm": float(item.get("rainfall", 0)),
                "temp_c": float(item.get("temperature", 28)),
                "wind_kph": float(item.get("wind_speed", 0)),
                "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
                "source": "PAGASA"
            })
    except Exception:
        return _generate_synthetic_rainfall()
    if not rows:
        return _generate_synthetic_rainfall()
    return pd.DataFrame(rows)


def _parse_observations(raw):
    rows = []
    try:
        items = raw.get("observations", raw.get("data", []))
        for item in items[:20]:
            rows.append({
                "station_id": item.get("stn", "PH-XXX"),
                "station_name": item.get("name", "Unknown"),
                "lat": float(item.get("lat", 12.0)),
                "lon": float(item.get("lon", 122.0)),
                "temp_c": float(item.get("temp", 28.0)),
                "pressure_hpa": float(item.get("slp", 1013.0)),
                "wind_kph": float(item.get("wspd", 0)),
                "rainfall_mm": float(item.get("rain", 0)),
                "humidity": float(item.get("rh", 80)),
                "timestamp": item.get("datetime", datetime.utcnow().isoformat()),
                "source": "PAGASA-AWS"
            })
    except Exception:
        return _generate_synthetic_observations()
    if not rows:
        return _generate_synthetic_observations()
    return pd.DataFrame(rows)


def _generate_synthetic_rainfall():
    """Generate realistic synthetic rainfall data for Philippine stations."""
    np.random.seed(int(time.time()) // 10800)  # Changes every 3hr
    rows = []
    base_time = datetime.utcnow()

    for sid, info in PAGASA_STATIONS.items():
        # Simulate typhoon effect — higher rain near Leyte
        typhoon_factor = 1.0
        if "LEY" in sid or "BIC" in sid:
            typhoon_factor = 3.5
        elif "ZAM" in sid or "DVO" in sid:
            typhoon_factor = 2.2

        rows.append({
            "station_id": sid,
            "station_name": info["name"],
            "lat": info["lat"] + np.random.normal(0, 0.001),
            "lon": info["lon"] + np.random.normal(0, 0.001),
            "rainfall_mm": max(0, np.random.exponential(8 * typhoon_factor)),
            "temp_c": round(27 + np.random.normal(0, 2), 1),
            "wind_kph": round(max(0, np.random.exponential(20) * typhoon_factor), 1),
            "pressure_hpa": round(1013 - (typhoon_factor - 1) * 15 + np.random.normal(0, 2), 2),
            "humidity": round(min(100, 75 + np.random.normal(0, 10)), 1),
            "timestamp": (base_time - timedelta(hours=np.random.randint(0, 3))).strftime("%Y-%m-%d %H:%M"),
            "source": "SYNTHETIC (PAGASA API unavailable)",
            "region": info["region"]
        })

    return pd.DataFrame(rows)


def _generate_synthetic_observations():
    return _generate_synthetic_rainfall()


def _generate_synthetic_typhoon():
    """Generate synthetic typhoon track data."""
    np.random.seed(int(time.time()) // 10800)
    base_lat, base_lon = 11.25, 125.5  # Near Leyte
    track = []
    for i in range(12):  # 12 track points, 6hr apart
        track.append({
            "datetime": (datetime.utcnow() - timedelta(hours=(11 - i) * 6)).isoformat(),
            "lat": base_lat + i * 0.3 + np.random.normal(0, 0.1),
            "lon": base_lon - i * 0.8 + np.random.normal(0, 0.1),
            "max_wind_kph": max(60, 185 - i * 5 + np.random.normal(0, 10)),
            "pressure_hpa": min(1005, 895 + i * 8),
            "category": "Typhoon" if i < 8 else "Tropical Storm",
            "signal": 4 if i < 6 else (3 if i < 9 else 2)
        })
    return {
        "name": "KRISTINE",
        "international_name": "TRAMI",
        "status": "TYPHOON",
        "track": track,
        "current": track[-1],
        "bulletin_number": 42,
        "issued": datetime.utcnow().isoformat()
    }


def compute_lyapunov(rainfall_series: np.ndarray, dt: float = 3.0) -> float:
    """Estimate max Lyapunov exponent from rainfall time series."""
    if len(rainfall_series) < 6:
        return 0.0
    diffs = np.diff(rainfall_series)
    diffs = diffs[diffs != 0]
    if len(diffs) < 2:
        return 0.0
    ratios = np.abs(diffs[1:] / (diffs[:-1] + 1e-10))
    lmx = np.mean(np.log(ratios + 1e-10)) / dt
    return max(0.0, round(float(lmx), 4))


def compute_entropy(series: np.ndarray, bins: int = 10) -> float:
    """Compute Shannon entropy of the series distribution."""
    if len(series) < 2:
        return 0.0
    hist, _ = np.histogram(series, bins=bins, density=True)
    hist = hist[hist > 0]
    entropy = -np.sum(hist * np.log2(hist + 1e-10)) * (series.max() - series.min()) / bins
    return round(float(entropy), 4)


def compute_chaos_index(lmax: float, entropy: float) -> int:
    """Map Lyapunov + Entropy to Chaos Index Level 0-5."""
    score = (lmax * 0.6 + entropy * 0.4)
    if score < 0.2:
        return 0
    elif score < 0.5:
        return 1
    elif score < 0.8:
        return 2
    elif score < 1.2:
        return 3
    elif score < 1.8:
        return 4
    else:
        return 5


def compute_predictability_horizon(lmax: float, delta: float = 0.01) -> float:
    """T* = (1/λmax) * ln(1/δ). Returns hours."""
    if lmax <= 0:
        return 72.0
    T = (1.0 / lmax) * np.log(1.0 / delta)
    return round(min(72.0, max(6.0, T)), 1)


def get_typhoon_track_geojson(typhoon_data: dict) -> dict:
    """Convert typhoon track to GeoJSON for map rendering."""
    track = typhoon_data.get("track", [])
    features = []
    coords = [[pt["lon"], pt["lat"]] for pt in track]

    if len(coords) >= 2:
        features.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": coords},
            "properties": {"name": typhoon_data.get("name", ""), "type": "track"}
        })

    for i, pt in enumerate(track):
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [pt["lon"], pt["lat"]]},
            "properties": {
                "name": f"T+{i*6}h",
                "wind": pt.get("max_wind_kph", 0),
                "pressure": pt.get("pressure_hpa", 1000),
                "signal": pt.get("signal", 1),
                "type": "track_point"
            }
        })

    return {"type": "FeatureCollection", "features": features}
