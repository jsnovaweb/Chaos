"""
Chaos Analytics Page — Lyapunov, Entropy, Bayesian analysis
"""
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.pagasa_fetcher import (
    fetch_pagasa_rainfall, compute_lyapunov, compute_entropy, compute_chaos_index
)

PLOTLY_THEME = dict(
    paper_bgcolor="#0d0f15",
    plot_bgcolor="#0d0f15",
    font=dict(family="JetBrains Mono, monospace", color="#8a9bb0", size=10),
    margin=dict(l=40, r=20, t=30, b=40),
    xaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
    yaxis=dict(gridcolor="#1e2535", linecolor="#1e2535", zeroline=False),
)


def render_chaos_analytics():
    st.markdown("""
    <div style="margin-bottom:16px;">
        <div style="font-family:'Rajdhani',sans-serif; font-size:1.6rem; font-weight:700; letter-spacing:0.05em; color:#e8ecf0;">Chaos Analytics</div>
        <div style="font-family:'Barlow Condensed',sans-serif; font-size:0.85rem; color:#4a5568; margin-top:2px;">
            Advanced deterministic chaos monitoring for the Philippine archipelago. Analyzing atmospheric volatility through non-linear dynamic modeling.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # State vector indicator
    st.markdown("""
    <div style="position:absolute; top:20px; right:20px; text-align:right; display:none;">
        <div style="font-size:0.6rem; letter-spacing:0.2em; color:#4a5568; text-transform:uppercase;">Current State Vector</div>
        <div style="font-family:'JetBrains Mono',monospace; color:#22cc88;">λ = +0.0421</div>
    </div>
    """, unsafe_allow_html=True)

    # Emergency alert
    st.markdown("""
    <div style="background:rgba(255,34,68,0.15); border:1px solid #ff2244; border-radius:2px; padding:6px 14px; display:inline-block; margin-bottom:16px;">
        <span style="color:#ff2244; font-family:'Rajdhani',sans-serif; font-weight:700; font-size:0.75rem; letter-spacing:0.15em; text-transform:uppercase;">⚠ EMERGENCY ALERT MODE</span>
    </div>
    """, unsafe_allow_html=True)

    rainfall_df = fetch_pagasa_rainfall()
    rain_series = rainfall_df["rainfall_mm"].values
    wind_series = rainfall_df["wind_kph"].values

    tab1, tab2, tab3 = st.tabs(["LYAPUNOV", "ENTROPY", "BAYESIAN"])

    with tab1:
        col_left, col_right = st.columns([3, 2])

        with col_left:
            st.markdown("""
            <div style="font-family:'Rajdhani',sans-serif; font-size:1rem; font-weight:600; letter-spacing:0.08em; color:#e8ecf0; margin-bottom:4px;">Divergence Spectrum</div>
            <div style="font-size:0.72rem; color:#4a5568; font-family:'Barlow Condensed',sans-serif;">Exponential separation of neighboring trajectories.</div>
            """, unsafe_allow_html=True)

            # Simulated Lyapunov spectrum
            np.random.seed(42)
            dims = [f"D{i}" for i in range(1, 9)]
            exponents = sorted([0.822, 0.45, 0.21, 0.08, -0.05, -0.22, -0.54, -0.88], reverse=True)
            colors = ["#3b8eff" if e > 0 else "#ff4444" for e in exponents]

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=dims, y=exponents,
                marker_color=colors,
                marker_line_width=0,
            ))
            fig.update_layout(
                **PLOTLY_THEME,
                height=280,
                showlegend=False,
                title=dict(text=f"<b>CONFIDENCE: 94.8%</b>", x=0.98, xanchor="right",
                           font=dict(size=11, color="#22cc88"))
            )
            st.plotly_chart(fig, use_container_width=True)

            # Stats row
            s1, s2, s3 = st.columns(3)
            s1.metric("MAX EXPONENT", "0.822 bits/s")
            s2.metric("DIMENSION (D2)", "7.14")
            s3.metric("RECURRENCE", "12.4%")

        with col_right:
            st.markdown("""
            <div style="background:#0d0f15; border:1px solid #1e2535; border-radius:4px; padding:16px;">
                <div style="font-family:'Rajdhani',sans-serif; font-size:0.8rem; letter-spacing:0.1em; color:#e8ecf0; margin-bottom:12px;">Σ Calculation Engine</div>
                <div style="background:#050609; border:1px solid #1e2535; border-radius:2px; padding:12px; font-family:'JetBrains Mono',monospace; font-size:0.7rem; color:#3b8eff; text-align:center; margin-bottom:12px;">
                    <div style="font-size:0.65rem; color:#4a5568; margin-bottom:6px; text-transform:uppercase; letter-spacing:0.1em;">ACTIVE EQUATION: PREDICTABILITY HORIZON</div>
                    <div style="font-size:1.1rem; color:#e8ecf0;">T* = 1 / λ<sub>max</sub> ln(1/δ)</div>
                    <div style="display:flex; justify-content:space-around; margin-top:8px; font-size:0.6rem; color:#4a5568;">
                        <span>λ<sub>max</sub>: Largest Lyapunov exponent</span>
                        <span>δ: Relative precision error</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            metrics_data = [
                ("Initial State Sensitivity (S)", "0.00314", 60),
                ("Phase Space Volume (V)", "0.9982", 95),
                ("Attractor Stability (A)", "High", 80),
            ]
            for label, val, pct in metrics_data:
                color = "#ff4444" if label == "Phase Space Volume (V)" else "#3b8eff"
                st.markdown(f"""
                <div style="padding:8px 0; border-bottom:1px solid #1e2535;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
                        <span style="font-family:'Barlow Condensed',sans-serif; font-size:0.75rem; color:#8a9bb0;">{label}</span>
                        <span style="font-family:'JetBrains Mono',monospace; font-size:0.75rem; color:#e8ecf0;">{val}</span>
                    </div>
                    <div style="background:#1e2535; height:2px; border-radius:1px;">
                        <div style="background:{color}; height:2px; width:{pct}%; border-radius:1px;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # Spatial Variance Map
        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
        col_map, col_regional = st.columns([3, 2])

        with col_map:
            st.markdown("""
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.9rem; font-weight:600; color:#e8ecf0; margin-bottom:4px;">Spatial Variance</div>
            <div style="font-size:0.65rem; color:#4a5568; letter-spacing:0.15em; text-transform:uppercase; margin-bottom:8px;">GEO-SYNCHRONOUS CHAOS MAPPING</div>
            """, unsafe_allow_html=True)

            import pydeck as pdk
            rain_df = fetch_pagasa_rainfall()
            heatmap_data = rain_df[["lat", "lon", "rainfall_mm"]].copy()

            heat_layer = pdk.Layer(
                "HeatmapLayer",
                data=heatmap_data,
                get_position=["lon", "lat"],
                get_weight="rainfall_mm",
                radius_pixels=60,
                intensity=1,
                threshold=0.05,
                color_range=[
                    [0, 25, 80, 50],
                    [0, 80, 180, 100],
                    [0, 180, 255, 150],
                    [255, 180, 0, 200],
                    [255, 60, 0, 220],
                    [255, 0, 0, 255],
                ],
            )

            chaos_view = pdk.ViewState(latitude=12.0, longitude=122.0, zoom=4.8, pitch=0)
            st.pydeck_chart(pdk.Deck(
                layers=[heat_layer],
                initial_view_state=chaos_view,
                map_style="mapbox://styles/mapbox/dark-v11",
                height=340,
            ), use_container_width=True)

            # Volatility labels
            st.markdown("""
            <div style="display:flex; gap:10px; flex-wrap:wrap; margin-top:6px;">
                <div style="background:rgba(34,204,136,0.1); border:1px solid #22cc88; padding:3px 10px; border-radius:2px; font-size:0.7rem; font-family:'Rajdhani',sans-serif; color:#22cc88; letter-spacing:0.1em;">LUZON VOLATILITY: Low (0.12)</div>
                <div style="background:rgba(255,170,0,0.1); border:1px solid #ffaa00; padding:3px 10px; border-radius:2px; font-size:0.7rem; font-family:'Rajdhani',sans-serif; color:#ffaa00; letter-spacing:0.1em;">VISAYAS: Moderate (0.48)</div>
                <div style="background:rgba(255,34,68,0.1); border:1px solid #ff2244; padding:3px 10px; border-radius:2px; font-size:0.7rem; font-family:'Rajdhani',sans-serif; color:#ff2244; letter-spacing:0.1em;">MINDANAO: Extreme (0.89)</div>
            </div>
            """, unsafe_allow_html=True)

        with col_regional:
            st.markdown("""
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.9rem; font-weight:600; color:#e8ecf0; margin-bottom:12px;">Regional Breakdown</div>
            """, unsafe_allow_html=True)

            regions = [
                ("NCR", "PREDICTABLE FLOW", "#3b8eff", 20),
                ("Bicol Region", "TROUGH INSTABILITY", "#ff4444", 78),
                ("Davao Gulf", "CRITICAL BIFURCATION", "#ff4444", 92),
                ("Ilocos Sur", "LINEAR RECOVERY", "#3b8eff", 25),
            ]
            for name, status, color, pct in regions:
                dot = "🔵" if color == "#3b8eff" else "🔴"
                st.markdown(f"""
                <div style="background:#0d0f15; border:1px solid #1e2535; border-radius:3px; padding:12px 14px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <div style="font-family:'Rajdhani',sans-serif; font-size:0.85rem; font-weight:600; color:#e8ecf0;">{name}</div>
                        <div style="font-size:0.65rem; letter-spacing:0.1em; text-transform:uppercase; color:#4a5568; font-family:'Rajdhani',sans-serif;">{status}</div>
                    </div>
                    <div style="width:10px; height:10px; background:{color}; border-radius:50%; box-shadow: 0 0 8px {color};"></div>
                </div>
                """, unsafe_allow_html=True)

        # 72-hour predictability
        st.markdown("""
        <div style="border-top:1px solid #1e2535; margin:16px 0 12px 0;"></div>
        <div style="font-family:'Rajdhani',sans-serif; font-size:1.3rem; font-weight:600; color:#e8ecf0;">72-Hour Predictability Horizon</div>
        <div style="font-size:0.8rem; color:#4a5568; margin-bottom:8px;">The temporal boundary where error amplification exceeds system information content.</div>
        """, unsafe_allow_html=True)

        hours = [12, 24, 36, 48, 60, 72]
        certainties = [99.2, 95.4, 82.1, 64.8, 31.2, 4.1]
        labels = ["Certainty Index"] * 4 + ["Chaos Critical", "Stochastic Noise"]
        colors = ["#22cc88", "#3b8eff", "#ffaa00", "#ff8833", "#ff4444", "#ff2244"]

        hcols = st.columns(6)
        for i, (h, c, lbl, col, hcol) in enumerate(zip(hours, certainties, labels, colors, hcols)):
            with hcol:
                st.markdown(f"""
                <div style="text-align:center; padding:10px 4px; border-top:2px solid {col}; background:#0d0f15;">
                    <div style="font-size:0.6rem; color:#4a5568; letter-spacing:0.15em; font-family:'Rajdhani',sans-serif; text-transform:uppercase; margin-bottom:4px;">HOUR {h}</div>
                    <div style="font-family:'JetBrains Mono',monospace; font-size:1.2rem; font-weight:600; color:{col};">{c}%</div>
                    <div style="font-size:0.6rem; color:#4a5568; font-family:'Barlow Condensed',sans-serif;">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

    with tab2:
        st.markdown("**Shannon Entropy Analysis**")
        # Time series entropy
        np.random.seed(7)
        t = np.linspace(0, 48, 200)
        entropy_ts = 0.5 + 0.3 * np.sin(t / 6) + 0.15 * np.random.randn(200)
        entropy_ts = np.clip(entropy_ts, 0, 2)

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=t, y=entropy_ts, mode="lines",
            line=dict(color="#3b8eff", width=1.5),
            fill="tozeroy", fillcolor="rgba(59,142,255,0.07)",
            name="H(P)"
        ))
        fig2.add_hline(y=0.89, line_dash="dot", line_color="#ff4444",
                       annotation_text="CURRENT: 0.89", annotation_position="top right")
        fig2.update_layout(**PLOTLY_THEME, height=280, title="Shannon Entropy Over Time (48h window)")
        st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        st.markdown("**Bayesian Probability Surface**")
        np.random.seed(99)
        x = np.linspace(0, 5, 40)
        y = np.linspace(0, 5, 40)
        X, Y = np.meshgrid(x, y)
        Z = np.exp(-0.3 * ((X - 2.5)**2 + (Y - 2.5)**2)) + 0.2 * np.random.randn(40, 40)

        fig3 = go.Figure(go.Heatmap(
            z=Z, x=x, y=y,
            colorscale=[[0, "#08090d"], [0.4, "#0a1830"], [0.7, "#1a4080"], [1, "#3b8eff"]],
            showscale=True,
        ))
        fig3.update_layout(**PLOTLY_THEME, height=300, title="Posterior Probability Distribution — Phase Space")
        st.plotly_chart(fig3, use_container_width=True)
