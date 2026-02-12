"""
Optimization endpoint.

Runs scipy L-BFGS-B optimizer and returns optimal parameters
with convergence trace for frontend visualization.
"""
from datetime import datetime, timezone
from fastapi import APIRouter

from app.schemas.request import OptimizeRequest
from app.schemas.response import OptimizeResponse, ConvergencePoint
from app.services.optimizer import optimize_rotor
from app.services.physics_model import compute_power
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["Optimization"])


@router.post("/optimize", response_model=OptimizeResponse)
def optimize(req: OptimizeRequest):
    """
    Find optimal Pitch and TSR to maximize power.

    Returns the optimal parameters, improvement metrics,
    and convergence trace for visualization.
    """
    now = datetime.now(timezone.utc)

    # Current power at default settings (pitch=0, tsr=7)
    current_power = float(compute_power(req.wind_speed, req.radius, 7.0, 0.0))

    # Run optimizer
    result = optimize_rotor(req.wind_speed, req.radius)
    max_power = result["max_power"]
    improvement = max_power - current_power
    improvement_pct = (improvement / current_power * 100) if current_power > 0 else 0.0

    # Build convergence trace
    trace = [
        ConvergencePoint(pitch=p["pitch"], tsr=p["tsr"], power=p["power"])
        for p in result["convergence_trace"]
    ]

    logger.info(
        f"Optimization: ws={req.wind_speed}, improvement={improvement_pct:.1f}%"
    )

    return OptimizeResponse(
        optimal_pitch=result["pitch"],
        optimal_tsr=result["tsr"],
        max_power_watts=max_power,
        max_power_mw=max_power / 1e6,
        current_power_watts=current_power,
        current_power_mw=current_power / 1e6,
        improvement_watts=improvement,
        improvement_mw=improvement / 1e6,
        improvement_percent=improvement_pct,
        success=result["success"],
        message=result["message"],
        n_iterations=result["n_iterations"],
        n_function_evals=result["n_function_evals"],
        convergence_trace=trace,
        wind_speed=req.wind_speed,
        radius=req.radius,
        timestamp=now,
    )
