"""
Prediction endpoint.

Thin route that validates input via Pydantic, delegates to the
appropriate service (physics or ML), and returns structured output.
"""
import pandas as pd
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException

from app.schemas.request import PredictRequest
from app.schemas.response import PredictResponse
from app.services.physics_model import compute_power, compute_cp, compute_swept_area
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["Prediction"])


def _get_ml_model():
    """Lazy import to avoid circular dependency with main app state."""
    from app.main import ml_model
    return ml_model


@router.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    """
    Predict wind turbine power output.

    - **physics** mode: Deterministic BEM calculation (no model needed).
    - **ml** mode: Random Forest surrogate (requires prior training).
    """
    now = datetime.now(timezone.utc)

    if req.mode == "physics":
        power = float(compute_power(req.wind_speed, req.radius, req.tsr, req.pitch))
    elif req.mode == "ml":
        model = _get_ml_model()
        if model is None:
            raise HTTPException(
                status_code=503,
                detail="ML model not trained. Call POST /train first.",
            )
        X = pd.DataFrame([{
            "wind_speed": req.wind_speed,
            "pitch": req.pitch,
            "radius": req.radius,
            "tsr": req.tsr,
        }])
        power = float(model.predict(X)[0])
    else:
        raise HTTPException(status_code=400, detail=f"Invalid mode: {req.mode}")

    cp = float(compute_cp(req.tsr, req.pitch))
    area = float(compute_swept_area(req.radius))

    logger.info(
        f"Prediction: mode={req.mode}, ws={req.wind_speed}, "
        f"power={power:.0f}W"
    )

    return PredictResponse(
        power_watts=power,
        power_mw=power / 1e6,
        cp=cp,
        swept_area_m2=area,
        mode=req.mode,
        wind_speed=req.wind_speed,
        pitch=req.pitch,
        radius=req.radius,
        tsr=req.tsr,
        timestamp=now,
    )
