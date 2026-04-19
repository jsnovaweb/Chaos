"""
Forecast Page — Live simulation view
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pydeck as pdk
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.pagasa_fetcher import fetch_pagasa_rainfall, fetch_pagasa_typhoon, compute_lyapunov, compute_entropy

PLOTLY_THEME = dict(
    paper_bgcolor="#0d0f15", plot_bgcolor="#0d0f15",
    font=dict(family="JetBrains Mono, monospace", color="#8a9bb0", size=10),
    margin=dict(l=40, r=20, t=30, b=40),
    xaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
    yaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
)


def render_forecast():
    # Top header bar
    col_t, col_badge = st.columns([5, 1])
    with col_t:
        st.markdown("""
        <div style="margin-bottom:8px;">
            <span style="font-family:'Rajdhani',sans-serif; font-size:1.1rem; font-weight:700; letter-spacing:0.05em; color:#e8ecf0;">CHAOSWATCH PH</span>
            <span style="margin:0 10px; color:#1e2535;">|</span>
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.75rem; letter-spacing:0.2em; color:#3b8eff; text-transform:uppercase; border-bottom:1px solid #3b8eff; padding-bottom:2px;">LIVE FORECAST SIMULATION</span>
        </div>
        """, unsafe_allow_html=True)
    with col_badge:
        st.markdown("""
        <div style="background:rgba(255,34,68,0.15); border:1px solid #ff2244; border-radius:20px; padding:4px 12px; text-align:center; margin-top:4px;">
            <span style="font-size:0.55rem; color:#ff4444;">⬤</span>
            <span style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; color:#ff4444; letter-spacing:0.15em;"> HIGH CHAOS DETECTED</span>
        </div>
        """, unsafe_allow_html=True)

    rainfall_df = fetch_pagasa_rainfall()
    typhoon = fetch_pagasa_typhoon()

    # Metrics tabs
    tab1, tab2, tab3 = st.tabs(["CORE METRICS", "STABILITY", "T* DECAY"])

    with tab1:
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("""
            <div class="card">
                <div class="card-title">λ_MAX (LYAPUNOV)</div>
                <div style="font-family:'JetBrains Mono',monospace; font-size:1.4rem; color:#3b8eff; font-weight:600;">1.24 <span style="font-size:0.7rem; color:#4a5568;">bits/h</span></div>
                <div style="background:#1e2535; height:3px; margin-top:6px; border-radius:1px;"><div style="background:#3b8eff; height:3px; width:72%;"></div></div>
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown("""
            <div class="card">
                <div class="card-title">H(P) (ENTROPY)</div>
                <div style="font-family:'JetBrains Mono',monospace; font-size:1.4rem; color:#3b8eff; font-weight:600;">0.89 <span style="font-size:0.7rem; color:#4a5568;">shannon</span></div>
                <div style="background:#1e2535; height:3px; margin-top:6px; border-radius:1px;"><div style="background:#3b8eff; height:3px; width:55%;"></div></div>
            </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown("""
            <div class="card">
                <div class="card-title">CHAOS INDEX (CI)</div>
                <div style="display:flex; align-items:center; gap:8px; margin-top:4px;">
                    <div style="display:flex; gap:3px;">
                        <div style="width:18px;height:5px;background:#ff4444;border-radius:1px;"></div>
                        <div style="width:18px;height:5px;background:#ff4444;border-radius:1px;"></div>
                        <div style="width:18px;height:5px;background:#ff4444;border-radius:1px;"></div>
                        <div style="width:18px;height:5px;background:#ff4444;border-radius:1px;"></div>
                        <div style="width:18px;height:5px;background:#1e2535;border-radius:1px;"></div>
                    </div>
                    <span style="font-family:'JetBrains Mono',monospace; font-size:1rem; color:#ff4444;">LEVEL 4</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Predictability horizon box
        st.markdown("""
        <div style="background:#0d0f15; border:1px solid #ff4444; border-radius:4px; padding:16px; margin-top:8px;">
            <div style="display:flex; justify-content:space-between; align-items:start;">
                <div>
                    <div style="font-family:'Rajdhani',sans-serif; font-size:0.6rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568; margin-bottom:4px;">PREDICTABILITY HORIZON</div>
                    <div style="display:flex; align-items:baseline; gap:6px;">
                        <span style="font-family:'JetBrains Mono',monospace; font-size:2.5rem; font-weight:600; color:#e8ecf0;">36h</span>
                        <span style="font-family:'Rajdhani',sans-serif; color:#22cc88; font-size:0.75rem; letter-spacing:0.1em;">RELIABLE</span>
                    </div>
                    <div style="font-size:0.72rem; color:#4a5568; margin-top:6px; font-style:italic;">
                        Confidence decay imminent at T+36h. Forecast divergence exceeds safety threshold (θ &gt; 15°).
                    </div>
                </div>
                <div style="color:#ff4444; font-size:1.4rem;">◑</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with tab2:
        # Stability over time
        np.random.seed(12)
        t = np.linspace(0, 72, 200)
        stability = 100 - t * 1.2 + 5 * np.sin(t / 4) + 3 * np.random.randn(200)
        stability = np.clip(stability, 0, 100)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=t, y=stability, mode="lines",
            line=dict(color="#22cc88", width=2),
            fill="tozeroy", fillcolor="rgba(34,204,136,0.05)",
        ))
        fig.add_vline(x=36, line_color="#ff4444", line_dash="dash",
                      annotation_text="CHAOS HORIZON", annotation_position="top")
        fig.update_layout(**PLOTLY_THEME, height=250, title="Stability Index Over 72h Forecast Window")
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        # T* decay curve
        t = np.linspace(0.01, 2.5, 200)
        t_star = (1.0 / t) * np.log(1 / 0.01)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=t, y=t_star, mode="lines",
            line=dict(color="#3b8eff", width=2),
        ))
        fig.add_vline(x=1.24, line_color="#ff4444", line_dash="dot",
                      annotation_text="λ_max=1.24", annotation_position="top right")
        fig.update_layout(
            **PLOTLY_THEME, height=250,
            title="T* Predictability Horizon vs λ_max",
            xaxis_title="λ_max", yaxis_title="T* (hours)"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Full map with typhoon track
    st.markdown("""
    <div style="height:8px;"></div>
    <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568; margin-bottom:6px;">
        LIVE FORECAST MAP — TYPHOON TRACK WITH CONE OF UNCERTAINTY
    </div>
    """, unsafe_allow_html=True)

    rain_df = fetch_pagasa_rainfall()
    typhoon_track = typhoon.get("track", [])

    layers = []

    # Rainfall heat
    heat = pdk.Layer(
        "HeatmapLayer",
        data=rain_df[["lat", "lon", "rainfall_mm"]],
        get_position=["lon", "lat"],
        get_weight="rainfall_mm",
        radius_pixels=50,
        color_range=[
            [0, 25, 100, 30],
            [0, 100, 200, 80],
            [255, 200, 0, 120],
            [255, 80, 0, 180],
            [255, 0, 0, 230],
        ],
    )
    layers.append(heat)

    if len(typhoon_track) >= 2:
        # Track line
        path_data = [{"path": [[p["lon"], p["lat"]] for p in typhoon_track]}]
        track_line = pdk.Layer("PathLayer", data=path_data, get_path="path",
                                get_color=[255, 60, 60, 200], get_width=3000,
                                width_min_pixels=2)
        layers.append(track_line)

        # Eye
        curr = typhoon_track[-1]
        eye_data = [{"lat": curr["lat"], "lon": curr["lon"]}]
        eye = pdk.Layer("ScatterplotLayer", data=eye_data,
                        get_position=["lon", "lat"], get_radius=40000,
                        get_fill_color=[255, 30, 30, 30],
                        get_line_color=[255, 30, 30, 255],
                        line_width_min_pixels=3, stroked=True)
        layers.append(eye)

        # Cone of uncertainty
        cone_points = []
        for i, pt in enumerate(typhoon_track[6:], start=6):
            spread = 0.3 * (i - 5)
            for offset in np.linspace(-spread, spread, 8):
                cone_points.append({"lat": pt["lat"] + offset * 0.5,
                                     "lon": pt["lon"] + offset * 0.5})
        if cone_points:
            uncertainty = pdk.Layer("ScatterplotLayer", data=cone_points,
                                     get_position=["lon", "lat"], get_radius=8000,
                                     get_fill_color=[255, 100, 0, 20])
            layers.append(uncertainty)

    view = pdk.ViewState(latitude=11.5, longitude=123.0, zoom=5.5, pitch=25, bearing=5)
    st.pydeck_chart(pdk.Deck(
        layers=layers, initial_view_state=view,
        map_style="mapbox://styles/mapbox/satellite-v9",
        height=380,
    ), use_container_width=True)

    # Timeline
    st.markdown("""
    <div style="background:#0d0f15; border:1px solid #1e2535; padding:10px 16px; border-radius:2px; margin-top:6px; display:flex; align-items:center; gap:16px; flex-wrap:wrap;">
        <span style="color:#3b8eff; font-size:0.65rem; font-family:'Rajdhani',sans-serif; letter-spacing:0.15em; text-transform:uppercase;">CURRENT: T+0H</span>
        <div style="flex:1; background:#1e2535; height:2px; border-radius:1px; position:relative;">
            <div style="background:#3b8eff; height:2px; width:6%; border-radius:1px;"></div>
        </div>
        <span style="color:#ff4444; font-size:0.65rem; font-family:'Rajdhani',sans-serif; letter-spacing:0.15em;">CHAOS HORIZON: T+36H</span>
        <span style="color:#4a5568; font-size:0.65rem; font-family:'Rajdhani',sans-serif; letter-spacing:0.1em;">FORECAST LIMIT: T+72H</span>
    </div>
    """, unsafe_allow_html=True)
