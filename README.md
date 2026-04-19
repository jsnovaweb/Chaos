# ChaosWatch PH — Meteorological Chaos Command

A Streamlit-based meteorological chaos analytics platform for the Philippine archipelago, inspired by the Precision & Chaos dashboard design.

## Architecture

```
chaoswatch_ph/
├── app.py                          # Main Streamlit entry point
├── requirements.txt
├── pages/
│   ├── dashboard.py                # Dashboard: Google Earth map + demo risk cards
│   ├── chaos_analytics.py          # Lyapunov / Entropy / Bayesian analytics
│   ├── forecast.py                 # Live forecast simulation + typhoon track
│   ├── calculations.py             # Mathematical transparency + live solver log
│   └── raw_dataset.py              # Telemetric matrix + lineage logs
├── utils/
│   └── pagasa_fetcher.py           # PAGASA API integration (3-hour refresh)
└── models/
    └── demographic_risk.py         # joblib ML model for demographic risk
```

## Features

### 🌍 Google Earth-Style Map (pydeck + Mapbox Satellite)
- Live rainfall intensity heatmap from PAGASA stations
- Animated typhoon track with cone of uncertainty
- Scatterplot of AWS station data
- Satellite-streets base layer (Google Earth feel)

### 📡 PAGASA API Integration
- Pulls from `pubfiles.pagasa.dost.gov.ph` every **3 hours** (`@st.cache_data(ttl=10800)`)
- Endpoints: rainfall, synoptic observations, typhoon bulletins
- Falls back to realistic synthetic data when API is unavailable
- Covers 8 Philippine AWS stations

### 🧮 Chaos Mathematics
- **Lyapunov Exponent (λ_max)** — Wolf algorithm estimation
- **Shannon Entropy H(P)** — rainfall distribution entropy
- **Chaos Index (CI)** — Level 0–5 composite score
- **Predictability Horizon T*** — `T* = (1/λ_max) * ln(1/δ)`
- **LORENZ-84/PH model** with Runge-Kutta 4 solver

### 🤖 Demographic Risk ML (joblib)
- **Model**: `MultiOutputClassifier(GradientBoostingClassifier)`
- **Inputs**: rainfall, wind, λ_max, entropy, CI, pressure, coastal distance, elevation, T*
- **Outputs**: Risk level (STABLE/ELEVATED/EXTREME/CRITICAL) for:
  - Fisherfolk
  - Informal Settlers
  - Farmers
  - Vulnerable Groups
- Model saved/loaded via `joblib.dump` / `joblib.load`

### 📊 Pages
| Page | Description |
|------|-------------|
| Dashboard | Live map, core metrics, demographic risk cards |
| Chaos Analytics | Divergence spectrum, spatial variance heatmap, 72h horizon |
| Forecast | Typhoon track map, T* decay, stability chart |
| Calculations | Live equations, pipeline log, solver accuracy |
| Raw Dataset | Telemetric matrix, lineage logs, station charts |

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run
streamlit run app.py
```

## Mapbox Token (for satellite basemap)
Add to `~/.streamlit/secrets.toml`:
```toml
MAPBOX_API_KEY = "your_mapbox_token_here"
```

Free tokens available at https://mapbox.com — required for satellite imagery.

Without a token, pydeck will use a free OpenStreetMap basemap instead.

## PAGASA Data
The app uses PAGASA's public open data portal. When the API is down or returns unexpected formats, the app automatically switches to synthetic data that simulates realistic Philippine weather patterns, with enhanced values near Leyte (typhoon simulation).

## Notes
- The joblib model is pre-trained on 3,000 synthetic samples and auto-saved on first run
- Chaos metrics are computed using the Farmer-Sidorowich algorithm approximation
- All times are UTC+8 (Philippine Standard Time) in display
