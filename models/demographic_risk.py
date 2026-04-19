"""
Demographic Risk Stratification Model
Trains and saves a scikit-learn model using joblib.
Predicts risk level for demographics: Fisherfolk, Informal Settlers, Farmers, Vulnerable Groups.
"""
import numpy as np
import pandas as pd
import os
import joblib
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.multioutput import MultiOutputClassifier

MODEL_PATH = os.path.join(os.path.dirname(__file__), "demographic_risk_model.joblib")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "feature_scaler.joblib")

RISK_LEVELS = ["STABLE", "ELEVATED", "EXTREME", "CRITICAL"]
DEMOGRAPHICS = ["fisherfolk", "informal_settlers", "farmers", "vulnerable_groups"]

def _generate_training_data(n: int = 3000):
    """Generate realistic synthetic training data based on meteorological inputs."""
    np.random.seed(42)
    X_rows = []
    y_rows = []

    for _ in range(n):
        rainfall = np.random.exponential(20)
        wind_kph = np.random.exponential(30)
        lmax = np.random.uniform(0, 2.5)
        entropy = np.random.uniform(0, 8)
        chaos_idx = np.random.randint(0, 5)
        pressure = np.random.normal(1010, 15)
        coastal_dist = np.random.uniform(0, 100)
        elevation = np.random.uniform(0, 500)
        t_star = np.random.uniform(6, 72)

        features = [rainfall, wind_kph, lmax, entropy, chaos_idx,
                    pressure, coastal_dist, elevation, t_star]
        X_rows.append(features)

        # Risk logic per demographic
        severity = (rainfall / 30) * 0.3 + (wind_kph / 100) * 0.3 + (lmax / 2) * 0.2 + (chaos_idx / 4) * 0.2

        def to_risk(base_severity, coastal_weight=0, elevation_weight=0, sensitivity=1.0):
            s = base_severity * sensitivity
            s += (1 - coastal_dist / 100) * coastal_weight
            s -= (elevation / 500) * elevation_weight
            s = np.clip(s + np.random.normal(0, 0.08), 0, 1)
            if s < 0.25: return 0  # STABLE
            elif s < 0.50: return 1  # ELEVATED
            elif s < 0.75: return 2  # EXTREME
            else: return 3           # CRITICAL

        y_rows.append([
            to_risk(severity, coastal_weight=0.35, elevation_weight=0.1, sensitivity=1.2),  # fisherfolk
            to_risk(severity, coastal_weight=0.30, elevation_weight=0.0, sensitivity=1.1),  # informal settlers
            to_risk(severity, coastal_weight=0.05, elevation_weight=0.2, sensitivity=0.9),  # farmers
            to_risk(severity, coastal_weight=0.10, elevation_weight=0.05, sensitivity=1.3), # vulnerable groups
        ])

    return np.array(X_rows), np.array(y_rows)


def train_and_save_model():
    """Train demographic risk model and save with joblib."""
    X, y = _generate_training_data(3000)

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Multi-output gradient boosting
    base_clf = GradientBoostingClassifier(
        n_estimators=150,
        max_depth=4,
        learning_rate=0.08,
        subsample=0.8,
        random_state=42
    )
    model = MultiOutputClassifier(base_clf, n_jobs=-1)
    model.fit(X_scaled, y)

    joblib.dump(model, MODEL_PATH, compress=3)
    joblib.dump(scaler, SCALER_PATH, compress=3)
    return model, scaler


def load_model():
    """Load model from disk, train if not found."""
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        return model, scaler
    return train_and_save_model()


def predict_demographic_risk(
    rainfall_mm: float,
    wind_kph: float,
    lmax: float,
    entropy: float,
    chaos_idx: int,
    pressure_hpa: float = 1010.0,
    coastal_dist_km: float = 5.0,
    elevation_m: float = 10.0,
    t_star: float = 36.0
) -> dict:
    """
    Predict risk level for each demographic group.
    Returns dict with risk level and probability for each group.
    """
    model, scaler = load_model()

    features = np.array([[
        rainfall_mm, wind_kph, lmax, entropy, chaos_idx,
        pressure_hpa, coastal_dist_km, elevation_m, t_star
    ]])
    features_scaled = scaler.transform(features)

    predictions = model.predict(features_scaled)[0]  # shape: (4,)
    probabilities = [est.predict_proba(features_scaled)[0] for est in model.estimators_]

    result = {}
    for i, demo in enumerate(DEMOGRAPHICS):
        risk_idx = int(predictions[i])
        proba = probabilities[i]
        result[demo] = {
            "level": RISK_LEVELS[risk_idx],
            "level_idx": risk_idx,
            "confidence": round(float(proba[risk_idx]) * 100, 1),
            "probabilities": {RISK_LEVELS[j]: round(float(p) * 100, 1) for j, p in enumerate(proba)},
            "recommendation": _get_recommendation(demo, RISK_LEVELS[risk_idx])
        }

    return result


def _get_recommendation(demographic: str, risk_level: str) -> str:
    recs = {
        "fisherfolk": {
            "STABLE": "Normal fishing operations. Monitor PAGASA advisories.",
            "ELEVATED": "Reduce offshore activities. Stay within coastal zones.",
            "EXTREME": "Immediate suspension of all maritime activities. Harbor lockdown sequence active.",
            "CRITICAL": "Emergency harbor lockdown. All vessels secured. Evacuation of coastal communities."
        },
        "informal_settlers": {
            "STABLE": "No immediate action required. Routine preparedness checks.",
            "ELEVATED": "Identify evacuation routes. Pre-position emergency supplies.",
            "EXTREME": "Forced evacuation for coastal and landslide-prone sectors. Priority relocation to Tier 1 shelters.",
            "CRITICAL": "Mandatory evacuation. All residents to designated evacuation centers. No exceptions."
        },
        "farmers": {
            "STABLE": "Normal agricultural operations. Monitor weather updates.",
            "ELEVATED": "Begin early harvest of mature crops. Secure livestock.",
            "EXTREME": "Secure livestock assets. Rapid harvest for high-value yield. Drainage clearing mandatory.",
            "CRITICAL": "Emergency livestock evacuation. Abandon fields. Secure seeds and equipment."
        },
        "vulnerable_groups": {
            "STABLE": "Routine health monitoring. Ensure medication supplies.",
            "ELEVATED": "Pre-position medical teams. Increase community health checks.",
            "EXTREME": "Priority medical support mobilization. Relocation of elderly and children to high-ground zones.",
            "CRITICAL": "Emergency medical deployment. Immediate evacuation of all at-risk individuals. Hospital pre-alert."
        }
    }
    return recs.get(demographic, {}).get(risk_level, "Follow local government directives.")


def get_feature_importance() -> dict:
    """Return feature importance from model."""
    model, _ = load_model()
    feature_names = ["Rainfall (mm)", "Wind (kph)", "λ_max", "Entropy",
                     "Chaos Index", "Pressure (hPa)", "Coastal Dist (km)",
                     "Elevation (m)", "T* (hrs)"]
    importance_avg = np.zeros(len(feature_names))
    for est in model.estimators_:
        importance_avg += est.feature_importances_
    importance_avg /= len(model.estimators_)
    return dict(zip(feature_names, importance_avg.tolist()))
