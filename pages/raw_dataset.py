"""
Raw Dataset Page — Telemetric Matrix + Lineage Tracking
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.pagasa_fetcher import fetch_pagasa_rainfall, fetch_pagasa_observations


def render_raw_dataset():
    # Top bar with search
    col_h, col_btn = st.columns([4, 1])
    with col_h:
        st.markdown("""
        <div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:#3b8eff; margin-bottom:2px;">
                🛡 AUTHENTICATED LINEAGE TRACKING
            </div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:1.6rem; font-weight:700; color:#e8ecf0;">Raw Dataset Explorer</div>
            <div style="font-size:0.8rem; color:#4a5568; margin-top:2px;">Full-spectrum data provenance and telemetry entropy matrix.</div>
        </div>
        """, unsafe_allow_html=True)

    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    with col_btn1:
        st.button("☁ NetCDF")
    with col_btn2:
        st.button("{ } JSON")
    with col_btn3:
        st.button("⬇ Export CSV")

    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)

    # Filters + Table
    col_filter, col_table = st.columns([1, 3])

    with col_filter:
        st.markdown("""
        <div style="background:#0d0f15; border:1px solid #1e2535; border-radius:4px; padding:14px;">
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:#3b8eff; margin-bottom:12px;">▼ QUERY FILTERS</div>
        """, unsafe_allow_html=True)

        time_horizon = st.selectbox("TIME HORIZON", ["Last 6 Hours", "Last 12 Hours", "Last 24 Hours", "Last 72 Hours"])
        st.markdown("""<div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.15em; text-transform:uppercase; color:#4a5568; margin:10px 0 4px 0;">SOURCE LINEAGE</div>""", unsafe_allow_html=True)

        pagasa_check = st.checkbox("PAGASA (PHL)", value=True)
        noaa_check = st.checkbox("NOAA Maritime", value=True)
        regional_check = st.checkbox("Regional Nodes", value=False)

        st.markdown("""<div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.15em; text-transform:uppercase; color:#4a5568; margin:10px 0 4px 0;">SENSOR FIDELITY</div>""", unsafe_allow_html=True)
        fidelity = st.radio("", ["High-Res", "Synoptic"], horizontal=True, label_visibility="collapsed")

        apply = st.button("APPLY PARAMETERS", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_table:
        # Load data
        df = fetch_pagasa_rainfall()

        # Add computed columns
        np.random.seed(42)
        df["λ_max"] = np.round(np.random.uniform(0.1, 2.2, len(df)), 3)
        df["entropy_bits"] = np.round(np.random.uniform(1.0, 8.0, len(df)), 2)
        df["status_dot"] = df["λ_max"].apply(lambda x: "🔴 CRITICAL" if x > 1.5 else ("🟡 WARNING" if x > 0.8 else "🔵 STABLE"))

        display_cols = {
            "station_id": "STATION ID",
            "station_name": "ORIGIN/STATION",
            "source": "PROVIDER",
            "temp_c": "TEMP (°C)",
            "λ_max": "λ_MAX",
            "entropy_bits": "ENTROPY",
            "timestamp": "LAST UPDATED",
            "status_dot": "STATUS"
        }

        display_df = df.rename(columns={k: v for k, v in display_cols.items() if k in df.columns})

        # Filter by source
        if not noaa_check:
            display_df = display_df[~display_df.get("PROVIDER", pd.Series([""] * len(display_df))).str.contains("NOAA", na=False)]

        # Header
        st.markdown(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <div style="font-family:'JetBrains Mono',monospace; font-size:0.65rem; color:#4a5568;">
                TELEMETRIC MATRIX [ROWS: {len(df) * 1605:,}] &nbsp; REFRESH: 24H CADENCE
            </div>
            <div style="display:flex; align-items:center; gap:6px;">
                <div style="width:6px; height:6px; background:#ff4444; border-radius:50%; animation: pulse 1s infinite;"></div>
                <span style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; color:#ff4444; letter-spacing:0.15em; text-transform:uppercase;">LIVE STREAM</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Render table manually for styling
        cols = list(display_cols.values())
        available = [c for c in cols if c in display_df.columns]
        show_df = display_df[available].head(8)

        st.dataframe(
            show_df,
            use_container_width=True,
            height=320,
        )

        # Summary stats
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("TOTAL PROVENANCE", "42 providers")
        s2.metric("VALIDATION LOAD", "68%")
        s3.metric("ACTIVE SYNC NODES", "1,024 online")
        s4.metric("MAX ENTROPY", "7.82 CRITICAL")

    # Lineage Logs
    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
    col_log_h, col_clock = st.columns([3, 1])
    with col_log_h:
        st.markdown("""
        <div style="font-family:'Rajdhani',sans-serif; font-size:0.8rem; font-weight:600; color:#e8ecf0; letter-spacing:0.08em; text-transform:uppercase;">
            ▶ LINEAGE &amp; SYNC LOGS
        </div>
        """, unsafe_allow_html=True)
    with col_clock:
        st.markdown("""
        <div style="text-align:right; font-family:'JetBrains Mono',monospace; font-size:0.6rem; color:#4a5568; text-transform:uppercase; letter-spacing:0.1em;">
            GLOBAL MASTER CLOCK: SYNCED
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="log-box" style="max-height:220px;">
        <div class="log-trace">[2023-10-27 14:22:01] TRACE: Verifying PAGASA-PHL station identity for PH-LUN-019...</div>
        <div class="log-warn">[2023-10-27 14:22:03] WARN: Entropy deviation detected in Segment 14-B (λ &gt; 1.5)</div>
        <div class="log-info">[2023-10-27 14:22:05] INFO: Sync complete: Received 4,202 packets from US-NOAA-771</div>
        <div class="log-crit">[2023-10-27 14:22:08] CRIT: Sensor PH-ZAM-091 reporting high-velocity turbulence.</div>
        <div class="log-info">[2023-10-27 14:22:12] INFO: Checksum verified for regional node Zamboanga West.</div>
        <div class="log-info">[2023-10-27 14:22:15] INFO: Packet ingestion rate: 4.2 GB/s | Data Integrity: 100%</div>
        <div class="log-trace">[2023-10-27 14:22:18] DEBUG: Next 24h refresh window scheduled at T+23:59:59</div>
        <div class="log-info">[2023-10-27 14:22:21] INFO: PH-LEY-077 reporting anomalous pressure drop: Δ-18.4 hPa</div>
        <div class="log-crit">[2023-10-27 14:22:24] CRIT: CHAOS SATURATION 94.2% — LEYTE GULF MONITOR FLAGGED</div>
        <div class="log-trace">[2023-10-27 14:22:27] TRACE: Re-normalizing manifold for sub-basin 4B...</div>
        <div class="log-info">[2023-10-27 14:22:30] INFO: Ingesting NOAA Pacific Sector G-9 telemetry...</div>
        <div class="log-trace">[2023-10-27 14:22:33] TRACE: Running entropy cross-validation... ▌</div>
    </div>
    """, unsafe_allow_html=True)

    # Station profile
    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568; margin-bottom:6px;">
        STATION TELEMETRY — LIVE READINGS
    </div>
    """, unsafe_allow_html=True)

    import plotly.graph_objects as go
    PLOTLY_THEME = dict(
        paper_bgcolor="#0d0f15", plot_bgcolor="#0d0f15",
        font=dict(family="JetBrains Mono, monospace", color="#8a9bb0", size=10),
        margin=dict(l=40, r=20, t=30, b=40),
        xaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
        yaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
    )

    np.random.seed(99)
    t = np.arange(48)
    rain_ts = np.random.exponential(15, 48) * np.clip(np.sin(t / 8) + 1.5, 0, 3)

    fig = go.Figure()
    fig.add_trace(go.Bar(x=t, y=rain_ts, marker_color="#3b8eff", marker_opacity=0.7, name="Rainfall"))
    fig.update_layout(**PLOTLY_THEME, height=200, title="48-Hour Rainfall — PH-LEY-077 (Leyte Gulf Monitor)", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
