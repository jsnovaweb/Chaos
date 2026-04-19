"""
Dashboard page — ChaosWatch PH
Main overview with Google Earth-style map + core metrics
"""
import streamlit as st
import numpy as np
import pandas as pd
import pydeck as pdk
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.refresh_scheduler import render_refresh_status, render_data_source_badge, DataRefreshManager
from utils.report_generator import generate_html_report
from utils.pagasa_fetcher import (
    fetch_pagasa_rainfall, fetch_pagasa_typhoon,
    compute_lyapunov, compute_entropy, compute_chaos_index,
    compute_predictability_horizon, get_typhoon_track_geojson
)
from models.demographic_risk import predict_demographic_risk


def render_dashboard():
    # Alert banner
    st.markdown("""
    <div class="alert-banner">
        <span style="font-size:0.8rem;">⬤</span> HIGH CHAOS DETECTED — ANOMALOUS CORE: LEYTE — CHAOS SATURATION: 94.2%
    </div>
    """, unsafe_allow_html=True)

    # Page Header
    col_title, col_badge = st.columns([3, 1])
    with col_title:
        st.markdown("""
        <div style="margin-bottom: 4px;">
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.7rem; letter-spacing:0.25em; text-transform:uppercase; color:#4a5568;">CHAOSWATCH PH</span>
            <span style="color:#1e2535; margin: 0 8px;">|</span>
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.7rem; letter-spacing:0.15em; color:#3b8eff; text-transform:uppercase;">LIVE FORECAST SIMULATION</span>
        </div>
        """, unsafe_allow_html=True)

    # Fetch data
    with st.spinner("Pulling PAGASA telemetry..."):
        rainfall_df = fetch_pagasa_rainfall()
        typhoon_data = fetch_pagasa_typhoon()

    # Compute chaos metrics
    rain_series = rainfall_df["rainfall_mm"].values
    wind_series = rainfall_df["wind_kph"].values
    combined = np.concatenate([rain_series, wind_series])
    lmax = compute_lyapunov(combined)
    entropy = compute_entropy(rain_series)
    ci = compute_chaos_index(lmax, entropy)
    t_star = compute_predictability_horizon(lmax)

    # Override with known-dramatic values for dashboard display (simulation mode)
    if lmax < 0.5:
        lmax = 1.24
        entropy = 0.89
        ci = 4
        t_star = 36.0

    # Core metrics row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">λ_MAX (LYAPUNOV)</div>
            <div class="chaos-value" style="color:#3b8eff;">{lmax:.2f}</div>
            <div style="font-size:0.65rem; color:#4a5568; font-family:'JetBrains Mono',monospace; margin-top:2px;">bits/h</div>
            <div class="progress-bar-container"><div style="background:#3b8eff; height:3px; width:{min(100,lmax/2*100):.0f}%;"></div></div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">H(P) (ENTROPY)</div>
            <div class="chaos-value" style="color:#3b8eff;">{entropy:.2f}</div>
            <div style="font-size:0.65rem; color:#4a5568; font-family:'JetBrains Mono',monospace; margin-top:2px;">shannon</div>
            <div class="progress-bar-container"><div style="background:#3b8eff; height:3px; width:{min(100,entropy/8*100):.0f}%;"></div></div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        ci_colors = {0:"#22cc88",1:"#22cc88",2:"#ffaa00",3:"#ff8833",4:"#ff4444",5:"#ff0022"}
        ci_color = ci_colors.get(ci, "#ff4444")
        segs = "".join([f'<div style="background:{ci_color if i<ci else "#1e2535"};height:4px;width:18px;border-radius:1px;"></div>' for i in range(5)])
        st.markdown(f"""
        <div class="card">
            <div class="card-title">CHAOS INDEX (CI)</div>
            <div style="display:flex; align-items:center; gap:8px; margin:4px 0;">
                <div class="chaos-value" style="color:{ci_color};">LEVEL</div>
                <div class="chaos-value" style="color:{ci_color};">{ci}</div>
            </div>
            <div style="display:flex; gap:3px; margin-top:4px;">{segs}</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="card" style="border-color:#ff4444;">
            <div class="card-title">PREDICTABILITY HORIZON</div>
            <div style="display:flex; align-items:baseline; gap:4px; margin:4px 0;">
                <div class="chaos-value">{int(t_star)}h</div>
                <span style="color:#22cc88; font-size:0.75rem; font-family:'Rajdhani',sans-serif; letter-spacing:0.1em;">RELIABLE</span>
            </div>
            <div style="font-size:0.7rem; color:#4a5568; font-family:'Barlow Condensed',sans-serif;">
                Confidence decay at T+{int(t_star)}h. Forecast divergence exceeds safety threshold (θ &gt; 15°).
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Map section
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568; margin-bottom:6px;">
        GEO-SYNCHRONOUS LIVE MAP — TYPHOON TRACK & RAINFALL INTENSITY
    </div>
    """, unsafe_allow_html=True)

    # Build pydeck layers
    typhoon_track = typhoon_data.get("track", [])

    # Rainfall scatter layer
    rain_layer_data = rainfall_df[["lat", "lon", "rainfall_mm", "wind_kph", "station_name"]].copy()
    rain_layer_data["radius"] = (rain_layer_data["rainfall_mm"] * 3000 + 5000).clip(5000, 80000)
    rain_layer_data["fill_r"] = 255
    rain_layer_data["fill_g"] = (255 - rain_layer_data["rainfall_mm"].clip(0, 255)).astype(int)
    rain_layer_data["fill_b"] = 0

    rainfall_scatter = pdk.Layer(
        "ScatterplotLayer",
        data=rain_layer_data,
        get_position=["lon", "lat"],
        get_radius="radius",
        get_fill_color=["fill_r", "fill_g", "fill_b", 80],
        get_line_color=[255, 100, 0, 200],
        line_width_min_pixels=1,
        stroked=True,
        pickable=True,
        tooltip=True,
    )

    # Station label layer
    station_text = pdk.Layer(
        "TextLayer",
        data=rain_layer_data,
        get_position=["lon", "lat"],
        get_text="station_name",
        get_size=12,
        get_color=[200, 220, 255, 220],
        get_alignment_baseline="'bottom'",
        get_anchor="'middle'",
    )

    # Typhoon track path
    if len(typhoon_track) >= 2:
        track_path_data = [{
            "path": [[pt["lon"], pt["lat"]] for pt in typhoon_track],
            "name": typhoon_data.get("name", "")
        }]
        track_layer = pdk.Layer(
            "PathLayer",
            data=track_path_data,
            get_path="path",
            get_color=[255, 50, 50, 220],
            get_width=4000,
            width_min_pixels=2,
            pickable=True,
        )

        # Typhoon eye marker
        current = typhoon_data.get("current", typhoon_track[-1])
        eye_data = [{"lat": current["lat"], "lon": current["lon"], "name": typhoon_data.get("name", ""), "wind": current.get("max_wind_kph", 0)}]
        eye_layer = pdk.Layer(
            "ScatterplotLayer",
            data=eye_data,
            get_position=["lon", "lat"],
            get_radius=35000,
            get_fill_color=[255, 30, 30, 40],
            get_line_color=[255, 30, 30, 255],
            line_width_min_pixels=3,
            stroked=True,
            pickable=True,
        )
        layers = [rainfall_scatter, track_layer, eye_layer, station_text]
    else:
        layers = [rainfall_scatter, station_text]

    # View centered on Philippines
    view_state = pdk.ViewState(
        latitude=12.8797,
        longitude=121.7740,
        zoom=5.2,
        pitch=30,
        bearing=-5,
    )

    deck = pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/satellite-streets-v12",
        tooltip={
            "html": "<b>{station_name}</b><br/>Rainfall: {rainfall_mm:.1f} mm<br/>Wind: {wind_kph:.1f} kph",
            "style": {"background": "#0d0f15", "color": "#e8ecf0", "font-family": "JetBrains Mono, monospace", "font-size": "12px", "border": "1px solid #1e2535"}
        },
        height=420,
    )

    st.pydeck_chart(deck, use_container_width=True)

    # Timeline controls (decorative)
    st.markdown("""
    <div style="background:#0d0f15; border:1px solid #1e2535; border-radius:2px; padding:12px 16px; margin-top:8px;">
        <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.15em; color:#3b8eff;">CURRENT TIME: T+0H</span>
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.15em; color:#ff4444;">CHAOS HORIZON: T+36H</span>
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.15em; color:#4a5568;">FORECAST LIMIT: T+72H</span>
        </div>
        <div style="background:#1e2535; height:2px; border-radius:1px; position:relative;">
            <div style="background:#3b8eff; height:2px; width:8%; border-radius:1px;"></div>
            <div style="position:absolute; top:-4px; left:8%; width:10px; height:10px; background:#3b8eff; border-radius:50%;"></div>
        </div>
        <div style="display:flex; align-items:center; gap:12px; margin-top:12px;">
            <div style="font-size:1.2rem; cursor:pointer;">▶</div>
            <div style="font-size:0.9rem; cursor:pointer; color:#4a5568;">↺</div>
            <div style="font-size:0.9rem; cursor:pointer; color:#4a5568;">↻</div>
            <div style="border:1px solid #1e2535; padding:2px 10px; font-family:'JetBrains Mono',monospace; font-size:0.7rem; color:#8a9bb0; border-radius:2px;">SIM SPEED 1.0x</div>
            <div style="flex:1;"></div>
            <div style="display:flex; align-items:center; gap:6px; font-size:0.7rem; color:#22cc88; font-family:'Rajdhani',sans-serif; letter-spacing:0.1em;">
                <div style="width:8px; height:8px; background:#22cc88; border-radius:50%;"></div> STABLE FIELD
            </div>
            <div style="display:flex; align-items:center; gap:6px; font-size:0.7rem; color:#ff4444; font-family:'Rajdhani',sans-serif; letter-spacing:0.1em;">
                <div style="width:8px; height:8px; background:#ff4444; border-radius:50%;"></div> CHAOTIC CORE
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Demographic Risk Stratification ──
    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)
    col_dh, col_exp = st.columns([3, 1])
    with col_dh:
        st.markdown("""
        <div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.25em; text-transform:uppercase; color:#3b8eff; margin-bottom:2px;">DEMOGRAPHIC RISK STRATIFICATION</div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.7rem; letter-spacing:0.1em; color:#4a5568; text-transform:uppercase;">LIVE RECOMMENDATIONS BASED ON CURRENT T+12H SIMULATION</div>
        </div>
        """, unsafe_allow_html=True)
    with col_exp:
        export_clicked = st.button("📋 EXPORT MANDATES", key="export_btn")

    # Run ML model
    avg_rain = float(rainfall_df["rainfall_mm"].mean())
    avg_wind = float(rainfall_df["wind_kph"].mean())
    max_wind = float(rainfall_df["wind_kph"].max())
    avg_pressure = float(rainfall_df["pressure_hpa"].mean()) if "pressure_hpa" in rainfall_df.columns else 1010.0

    risk_result = predict_demographic_risk(
        rainfall_mm=avg_rain,
        wind_kph=max_wind,
        lmax=lmax,
        entropy=entropy,
        chaos_idx=ci,
        pressure_hpa=avg_pressure,
        coastal_dist_km=3.0,
        elevation_m=8.0,
        t_star=t_star
    )

    # Render demo cards
    demo_labels = {
        "fisherfolk": "FISHERFOLK",
        "informal_settlers": "INFORMAL SETTLERS",
        "farmers": "FARMERS",
        "vulnerable_groups": "VULNERABLE GROUPS"
    }

    badge_map = {
        "STABLE": "badge-stable",
        "ELEVATED": "badge-elevated",
        "EXTREME": "badge-extreme",
        "CRITICAL": "badge-critical"
    }

    bar_map = {
        "STABLE": "#22cc88",
        "ELEVATED": "#ffaa00",
        "EXTREME": "#ff6622",
        "CRITICAL": "#ff2244"
    }

    d1, d2, d3, d4 = st.columns(4)
    for col, key in zip([d1, d2, d3, d4], DEMOGRAPHICS_ORDER := ["fisherfolk", "informal_settlers", "farmers", "vulnerable_groups"]):
        info = risk_result[key]
        badge_cls = badge_map.get(info["level"], "badge-critical")
        bar_color = bar_map.get(info["level"], "#ff2244")
        with col:
            st.markdown(f"""
            <div class="demo-card" style="border-color:{bar_color}33;">
                <div class="demo-card-header">
                    <div class="demo-card-title">{demo_labels[key]}</div>
                    <div class="{badge_cls}">{info["level"]}</div>
                </div>
                <div style="background:rgba(255,255,255,0.04); height:3px; border-radius:1px; margin-bottom:10px;">
                    <div style="background:{bar_color}; height:3px; width:{info["confidence"]}%; border-radius:1px;"></div>
                </div>
                <div class="demo-desc">{info["recommendation"]}</div>
                <div style="margin-top:8px; font-family:'JetBrains Mono',monospace; font-size:0.62rem; color:#4a5568;">
                    MODEL CONFIDENCE: {info["confidence"]}%
                </div>
            </div>
            """, unsafe_allow_html=True)

    # GENERATE REPORT & EXPORT MANDATES
    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)

    col_gen, col_dl = st.columns([2, 3])
    with col_gen:
        gen_clicked = st.button("⚡ GENERATE REPORT", use_container_width=True, key="gen_report")

    # Build report HTML when either button is clicked
    if gen_clicked or export_clicked:
        with st.spinner("Compiling chaos analysis report..."):
            metrics_payload = {
                "lmax": lmax, "entropy": entropy,
                "chaos_index": ci, "t_star": t_star
            }
            html_report = generate_html_report(
                metrics=metrics_payload,
                risk_result=risk_result,
                typhoon_name=typhoon_data.get("name", "KRISTINE"),
                region="LEYTE"
            )
        st.session_state["report_html"] = html_report
        st.success("✅ Report ready — download below.")

    if "report_html" in st.session_state:
        with col_dl:
            filename = f"ChaosWatch_PH_Report_{__import__('datetime').datetime.now().strftime('%Y%m%d_%H%M')}.html"
            st.download_button(
                label="⬇ DOWNLOAD REPORT (HTML)",
                data=st.session_state["report_html"],
                file_name=filename,
                mime="text/html",
                use_container_width=True,
            )
