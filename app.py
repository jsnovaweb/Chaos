import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title="ChaosWatch PH — Meteorological Command",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject global CSS theme
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@300;400;500;600;700&family=JetBrains+Mono:wght@300;400;600&family=Barlow+Condensed:wght@300;400;500;600;700&display=swap');

:root {
    --bg-primary: #08090d;
    --bg-secondary: #0d0f15;
    --bg-card: #11141c;
    --bg-card2: #161920;
    --accent-blue: #3b8eff;
    --accent-red: #ff4444;
    --accent-orange: #ff8833;
    --accent-green: #22cc88;
    --accent-yellow: #ffcc00;
    --text-primary: #e8ecf0;
    --text-secondary: #8a9bb0;
    --text-dim: #4a5568;
    --border: #1e2535;
    --border-bright: #2a3555;
    --chaos-critical: #ff2244;
    --chaos-extreme: #ff6622;
    --chaos-elevated: #ffaa00;
    --chaos-stable: #22cc88;
}

html, body, [class*="css"] {
    font-family: 'Barlow Condensed', sans-serif;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

.stApp {
    background-color: var(--bg-primary) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #08090d !important;
    border-right: 1px solid var(--border-bright) !important;
    width: 220px !important;
}

section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown span,
section[data-testid="stSidebar"] label {
    color: var(--text-secondary) !important;
    font-family: 'Rajdhani', sans-serif;
    letter-spacing: 0.08em;
    font-size: 0.78rem;
    text-transform: uppercase;
}

/* Hide default streamlit nav elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Custom scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border-bright); border-radius: 2px; }

/* Metrics */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 4px !important;
    padding: 12px 16px !important;
}

[data-testid="stMetricLabel"] {
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.12em !important;
    color: var(--text-secondary) !important;
    text-transform: uppercase !important;
}

[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.6rem !important;
    color: var(--accent-blue) !important;
    font-weight: 600 !important;
}

/* Buttons */
.stButton > button {
    background: transparent !important;
    border: 1px solid var(--border-bright) !important;
    color: var(--text-secondary) !important;
    font-family: 'Rajdhani', sans-serif !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    font-size: 0.75rem !important;
    border-radius: 2px !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    border-color: var(--accent-blue) !important;
    color: var(--accent-blue) !important;
    background: rgba(59,142,255,0.05) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid var(--border) !important;
    gap: 0 !important;
}

.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-dim) !important;
    font-family: 'Rajdhani', sans-serif !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    font-size: 0.8rem !important;
    padding: 8px 20px !important;
    border-bottom: 2px solid transparent !important;
}

.stTabs [aria-selected="true"] {
    color: var(--accent-blue) !important;
    border-bottom: 2px solid var(--accent-blue) !important;
}

/* Selectbox, inputs */
.stSelectbox select, .stTextInput input {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
}

/* Progress bars */
.stProgress > div > div {
    background: var(--accent-blue) !important;
}

/* DataFrames */
.stDataFrame {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
}

/* Headers */
h1, h2, h3 {
    font-family: 'Rajdhani', sans-serif !important;
    letter-spacing: 0.05em !important;
    color: var(--text-primary) !important;
}

.chaos-header {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin-bottom: 4px;
}

.chaos-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.2rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1;
}

.badge-critical {
    background: rgba(255,34,68,0.15);
    border: 1px solid var(--chaos-critical);
    color: var(--chaos-critical);
    padding: 2px 8px;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 600;
    border-radius: 2px;
}

.badge-extreme {
    background: rgba(255,102,34,0.15);
    border: 1px solid var(--chaos-extreme);
    color: var(--chaos-extreme);
    padding: 2px 8px;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 600;
    border-radius: 2px;
}

.badge-elevated {
    background: rgba(255,170,0,0.15);
    border: 1px solid var(--chaos-elevated);
    color: var(--chaos-elevated);
    padding: 2px 8px;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 600;
    border-radius: 2px;
}

.badge-stable {
    background: rgba(34,204,136,0.15);
    border: 1px solid var(--chaos-stable);
    color: var(--chaos-stable);
    padding: 2px 8px;
    font-size: 0.65rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 600;
    border-radius: 2px;
}

.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 16px;
    margin-bottom: 12px;
}

.card-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin-bottom: 8px;
}

.log-box {
    background: #050609;
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: var(--text-secondary);
    max-height: 200px;
    overflow-y: auto;
    line-height: 1.6;
}

.log-trace { color: #4a6080; }
.log-info { color: #22cc88; }
.log-warn { color: #ffaa00; }
.log-crit { color: #ff4444; }

.sidebar-logo {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    font-size: 1.1rem;
    color: white;
    letter-spacing: 0.05em;
    padding: 4px 0;
}
.sidebar-sub {
    font-size: 0.6rem;
    letter-spacing: 0.3em;
    color: var(--text-dim);
    text-transform: uppercase;
}

.alert-banner {
    background: rgba(255,34,68,0.1);
    border: 1px solid rgba(255,34,68,0.4);
    border-radius: 2px;
    padding: 8px 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.75rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--chaos-critical);
    font-weight: 600;
    margin-bottom: 16px;
    animation: pulse-red 2s infinite;
}

@keyframes pulse-red {
    0%, 100% { border-color: rgba(255,34,68,0.4); }
    50% { border-color: rgba(255,34,68,0.9); }
}

.progress-bar-container {
    background: rgba(255,255,255,0.05);
    height: 3px;
    border-radius: 1px;
    overflow: hidden;
    margin-top: 6px;
}

.demo-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 16px;
    height: 100%;
}

.demo-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.demo-card-title {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 600;
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-primary);
}

.demo-desc {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.5;
    font-style: italic;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# Import page modules
from pages.dashboard import render_dashboard
from pages.chaos_analytics import render_chaos_analytics
from pages.forecast import render_forecast
from pages.calculations import render_calculations
from pages.raw_dataset import render_raw_dataset

# Sidebar Navigation
with st.sidebar:
    st.markdown("""
    <div style="padding: 16px 8px 24px 8px; border-bottom: 1px solid #1e2535; margin-bottom: 16px;">
        <div class="sidebar-logo">PRECISION &amp; CHAOS</div>
        <div class="sidebar-sub">Meteorological Command</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "",
        ["Dashboard", "Chaos Analytics", "Forecast", "Calculations", "Raw Dataset"],
        label_visibility="collapsed"
    )

    # Live refresh countdown
    try:
        from utils.refresh_scheduler import render_refresh_status
        render_refresh_status()
    except Exception:
        pass

    st.markdown("""
    <div style="position: fixed; bottom: 20px; left: 0; width: 220px; padding: 0 16px;">
        <div style="border: 1px solid #1e2535; border-radius: 2px; padding: 10px; margin-bottom: 12px;">
            <div style="font-size:0.6rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568; margin-bottom:4px;">Raw Input Status</div>
            <div style="display:flex; align-items:center; gap:6px;">
                <div style="width:6px; height:6px; background:#22cc88; border-radius:50%; box-shadow: 0 0 6px #22cc88;"></div>
                <span style="font-size:0.75rem; color:#e8ecf0; font-family:'Rajdhani',sans-serif;">24H Cycle Active</span>
            </div>
            <div style="font-size:0.65rem; color:#4a5568; margin-top:4px; font-family:'JetBrains Mono',monospace;">Next sync: 02:42:11</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Route pages
if page == "Dashboard":
    render_dashboard()
elif page == "Chaos Analytics":
    render_chaos_analytics()
elif page == "Forecast":
    render_forecast()
elif page == "Calculations":
    render_calculations()
elif page == "Raw Dataset":
    render_raw_dataset()
