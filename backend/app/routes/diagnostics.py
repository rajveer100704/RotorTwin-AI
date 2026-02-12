"""
Diagnostics endpoint.

Provides uncertainty-aware prediction with optional power curve data.
Used by the frontend's monitoring page.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from app.schemas.request import DiagnosticsRequest
from app.schemas.response import DiagnosticsResponse, PowerCurvePoint
from app.services.physics_model import compute_power
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["Diagnostics"])


def _get_ue_model():
    from app.main import ue_model
    return ue_model


@router.post("/diagnostics", response_model=DiagnosticsResponse)
def diagnostics(req: DiagnosticsRequest):
    """
    Run diagnostics: physics prediction, ML uncertainty, and power curve.
    """
    now = datetime.now(timezone.utc)

    # Physics prediction
    phys_power = float(compute_power(req.wind_speed, req.radius, req.tsr, req.pitch))

    # Uncertainty prediction
    ue = _get_ue_model()
    ml_mean = ml_std = ci_lower = ci_upper = error_pct = None

    if ue is not None:
        X_single = pd.DataFrame([{
            "wind_speed": req.wind_speed,
            "pitch": req.pitch,
            "radius": req.radius,
            "tsr": req.tsr,
        }])
        mean_pred, std_pred = ue.predict_uncertainty(X_single)
        lower, upper = ue.confidence_interval(mean_pred, std_pred)

        ml_mean = float(mean_pred[0])
        ml_std = float(std_pred[0])
        ci_lower = float(lower[0])
        ci_upper = float(upper[0])

        if phys_power > 0:
            error_pct = abs(ml_mean - phys_power) / phys_power * 100

    # Power curve (optional)
    power_curve = None
    if req.include_power_curve:
        ws_range = np.linspace(3, 25, 50)
        curve_points = []

        for ws in ws_range:
            pp = float(compute_power(ws, req.radius, req.tsr, req.pitch))
            point = PowerCurvePoint(
                wind_speed=float(ws),
                physics_power_mw=pp / 1e6,
            )

            if ue is not None:
                X_batch = pd.DataFrame([{
                    "wind_speed": float(ws),
                    "pitch": req.pitch,
                    "radius": req.radius,
                    "tsr": req.tsr,
                }])
                m, s = ue.predict_uncertainty(X_batch)
                lo, hi = ue.confidence_interval(m, s)
                point.ml_mean_mw = float(m[0]) / 1e6
                point.ci_lower_mw = float(lo[0]) / 1e6
                point.ci_upper_mw = float(hi[0]) / 1e6

            curve_points.append(point)
        power_curve = curve_points

    return DiagnosticsResponse(
        physics_power_watts=phys_power,
        physics_power_mw=phys_power / 1e6,
        ml_mean_watts=ml_mean,
        ml_mean_mw=ml_mean / 1e6 if ml_mean else None,
        ml_std_watts=ml_std,
        ci_lower_watts=ci_lower,
        ci_upper_watts=ci_upper,
        ci_lower_mw=ci_lower / 1e6 if ci_lower else None,
        ci_upper_mw=ci_upper / 1e6 if ci_upper else None,
        error_percent=error_pct,
        power_curve=power_curve,
        timestamp=now,
    )
