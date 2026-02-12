"""
Model statistics endpoint.

Computes drift detection metrics (PSI) and calibration data
by comparing the trained model against fresh random samples.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from sklearn.metrics import r2_score

from app.schemas.response import (
    ModelStatsResponse, DriftFeature, CalibrationBin
)
from app.services.physics_model import compute_power
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["Monitoring"])


def _get_ml_model():
    from app.main import ml_model
    return ml_model


def _psi(reference: np.ndarray, current: np.ndarray, n_bins: int = 10):
    """
    Population Stability Index between two distributions.
    Returns (psi_value, bin_edges, ref_density, cur_density).
    """
    combined = np.concatenate([reference, current])
    bin_edges = np.linspace(combined.min(), combined.max(), n_bins + 1)

    ref_counts, _ = np.histogram(reference, bins=bin_edges)
    cur_counts, _ = np.histogram(current, bins=bin_edges)

    ref_pct = (ref_counts + 1) / (len(reference) + n_bins)
    cur_pct = (cur_counts + 1) / (len(current) + n_bins)

    psi_val = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
    return psi_val, bin_edges.tolist(), ref_pct.tolist(), cur_pct.tolist()


@router.get("/model-stats", response_model=ModelStatsResponse)
def model_stats():
    """
    Compute drift detection (PSI) and calibration data.

    Generates a reference dataset and a 'current' dataset with slight
    distribution shift to simulate realistic drift monitoring.
    """
    model = _get_ml_model()
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="ML model not trained. Call POST /train first.",
        )

    np.random.seed(42)
    n = 2000

    # Reference distribution (same as training)
    ref_ws = np.random.uniform(3, 25, n)
    ref_pitch = np.random.uniform(-2, 15, n)
    ref_radius = np.random.uniform(30, 80, n)
    ref_tsr = np.random.uniform(4, 10, n)

    # Current distribution (slightly shifted — simulates operational drift)
    np.random.seed(99)
    cur_ws = np.random.uniform(4, 23, n)       # narrower range
    cur_pitch = np.random.uniform(-1, 13, n)    # slight shift
    cur_radius = np.random.uniform(35, 75, n)   # narrower
    cur_tsr = np.random.uniform(4.5, 9.5, n)    # narrower

    # PSI for each feature
    features = {
        "wind_speed": (ref_ws, cur_ws),
        "pitch": (ref_pitch, cur_pitch),
        "radius": (ref_radius, cur_radius),
        "tsr": (ref_tsr, cur_tsr),
    }

    drift_features = []
    psi_values = []
    for name, (ref, cur) in features.items():
        psi_val, bins, ref_d, cur_d = _psi(ref, cur)
        psi_values.append(psi_val)
        drift_features.append(DriftFeature(
            feature=name,
            psi=round(psi_val, 4),
            bins=[round(b, 2) for b in bins],
            reference_density=[round(d, 4) for d in ref_d],
            current_density=[round(d, 4) for d in cur_d],
        ))

    overall_drift = float(np.mean(psi_values))
    if overall_drift < 0.1:
        drift_status = "stable"
    elif overall_drift < 0.25:
        drift_status = "warning"
    else:
        drift_status = "drifted"

    # ── Calibration: predicted vs actual on reference data ──
    ref_df = pd.DataFrame({
        "wind_speed": ref_ws,
        "pitch": ref_pitch,
        "radius": ref_radius,
        "tsr": ref_tsr,
    })

    # Actual = physics model
    actual = np.array([
        compute_power(w, r, t, p)
        for w, r, t, p in zip(ref_ws, ref_radius, ref_tsr, ref_pitch)
    ])

    # Predicted = ML model
    predicted = model.predict(ref_df)

    # Subsample for scatter
    idx = np.random.choice(len(predicted), size=min(200, len(predicted)), replace=False)
    scatter_pred = [round(float(predicted[i]) / 1e6, 4) for i in idx]
    scatter_act = [round(float(actual[i]) / 1e6, 4) for i in idx]

    # Calibration bins (deciles)
    n_bins = 10
    sorted_idx = np.argsort(predicted)
    bin_size = len(predicted) // n_bins
    cal_bins = []
    for i in range(n_bins):
        start = i * bin_size
        end = start + bin_size if i < n_bins - 1 else len(predicted)
        cal_bins.append(CalibrationBin(
            predicted_mean=round(float(np.mean(predicted[sorted_idx[start:end]])) / 1e6, 4),
            actual_mean=round(float(np.mean(actual[sorted_idx[start:end]])) / 1e6, 4),
            count=end - start,
        ))

    r2_cal = float(r2_score(actual, predicted))

    return ModelStatsResponse(
        drift_features=drift_features,
        overall_drift=round(overall_drift, 4),
        drift_status=drift_status,
        calibration_bins=cal_bins,
        calibration_points_predicted=scatter_pred,
        calibration_points_actual=scatter_act,
        r2_calibration=round(r2_cal, 4),
        timestamp=datetime.now(timezone.utc),
    )
