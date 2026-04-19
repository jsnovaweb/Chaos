"""
ChaosWatch PH — Auto-Refresh Scheduler
Manages the 3-hour PAGASA data pull cycle and displays a live countdown.
Import and call `render_refresh_status()` in any page sidebar or header.
"""
import streamlit as st
from datetime import datetime, timedelta
import time
import threading


def get_next_sync_time() -> datetime:
    """Returns the next 3-hour boundary (00:00, 03:00, 06:00, ... UTC+8)."""
    now = datetime.utcnow()
    # Shift to PHT (UTC+8)
    pht = now + timedelta(hours=8)
    current_hour = pht.hour
    next_boundary_hour = ((current_hour // 3) + 1) * 3
    if next_boundary_hour >= 24:
        next_boundary_hour = 0
        pht_next = pht.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    else:
        pht_next = pht.replace(hour=next_boundary_hour, minute=0, second=0, microsecond=0)
    return pht_next


def seconds_until_next_sync() -> int:
    """Seconds remaining until next 3-hour sync."""
    now_pht = datetime.utcnow() + timedelta(hours=8)
    next_sync = get_next_sync_time()
    delta = next_sync - now_pht
    return max(0, int(delta.total_seconds()))


def format_countdown(seconds: int) -> str:
    """Format seconds as HH:MM:SS."""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def render_refresh_status():
    """
    Renders a compact refresh status widget.
    Call this in the sidebar or at the top of any page.
    Auto-refreshes the Streamlit page when the cycle completes.
    """
    secs = seconds_until_next_sync()
    countdown = format_countdown(secs)
    next_sync = get_next_sync_time()

    st.markdown(f"""
    <div style="background:#050609; border:1px solid #1e2535; border-radius:2px; padding:10px 12px; margin-bottom:8px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.6rem; letter-spacing:0.2em; text-transform:uppercase; color:#4a5568;">DATA REFRESH CYCLE</div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:0.6rem; letter-spacing:0.15em; text-transform:uppercase; color:#3b8eff; border:1px solid #3b8eff; padding:1px 6px; border-radius:2px;">EVERY 24H</div>
        </div>
        <div style="font-family:'JetBrains Mono',monospace; font-size:0.75rem; color:#e8ecf0; margin-bottom:2px;">
            NEXT SYNC: <span style="color:#ffaa00;">{countdown}</span>
        </div>
        <div style="font-size:0.6rem; color:#4a5568; font-family:'JetBrains Mono',monospace;">
            {next_sync.strftime('%Y-%m-%d %H:%M')} PHT
        </div>
        <div style="background:#1e2535; height:2px; border-radius:1px; margin-top:6px;">
            <div style="background:#3b8eff; height:2px; border-radius:1px; width:{100 - (secs / 10800 * 100):.0f}%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Auto-refresh every 60 seconds to update countdown
    # (Full data refresh is handled by @st.cache_data(ttl=10800) in pagasa_fetcher.py)
    if "last_auto_refresh" not in st.session_state:
        st.session_state.last_auto_refresh = time.time()

    elapsed = time.time() - st.session_state.last_auto_refresh
    if elapsed > 60:
        st.session_state.last_auto_refresh = time.time()
        st.rerun()


def render_data_source_badge(is_live: bool = True, source: str = "PAGASA"):
    """Renders a live/synthetic data badge."""
    if is_live:
        color = "#22cc88"
        label = f"● LIVE — {source}"
    else:
        color = "#ffaa00"
        label = f"◌ SYNTHETIC — {source} UNAVAILABLE"

    st.markdown(f"""
    <div style="display:inline-block; border:1px solid {color}33; background:{color}11; border-radius:2px; padding:2px 8px; margin-bottom:8px;">
        <span style="font-family:'Rajdhani',sans-serif; font-size:0.6rem; letter-spacing:0.15em; text-transform:uppercase; color:{color};">{label}</span>
    </div>
    """, unsafe_allow_html=True)


class DataRefreshManager:
    """
    Manages background data refresh state in Streamlit session.
    Usage:
        manager = DataRefreshManager()
        if manager.should_refresh():
            data = fetch_pagasa_rainfall()
            manager.mark_refreshed()
    """

    def __init__(self):
        if "last_data_fetch" not in st.session_state:
            st.session_state.last_data_fetch = 0
        if "fetch_count" not in st.session_state:
            st.session_state.fetch_count = 0
        if "data_source_live" not in st.session_state:
            st.session_state.data_source_live = False

    def should_refresh(self) -> bool:
        elapsed = time.time() - st.session_state.last_data_fetch
        return elapsed >= 10800  # 3 hours

    def mark_refreshed(self, is_live: bool = False):
        st.session_state.last_data_fetch = time.time()
        st.session_state.fetch_count += 1
        st.session_state.data_source_live = is_live

    @property
    def fetch_count(self) -> int:
        return st.session_state.fetch_count

    @property
    def is_live(self) -> bool:
        return st.session_state.data_source_live

    def time_since_last_fetch(self) -> str:
        elapsed = int(time.time() - st.session_state.last_data_fetch)
        return format_countdown(elapsed)
