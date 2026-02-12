"""
Rotor optimizer using scipy differential evolution (global) + L-BFGS-B (local refine).

Finds optimal Pitch and TSR to maximize aerodynamic power
for a given wind speed and radius.

Uses differential evolution for global search (avoids boundary-stuck solutions),
then polishes with L-BFGS-B for precision.
"""
import numpy as np
from scipy.optimize import differential_evolution, minimize
from typing import Dict, Any, List

from app.services.physics_model import compute_power
from app.core.logging import get_logger

logger = get_logger(__name__)


def optimize_rotor(
    wind_speed: float,
    radius: float,
) -> Dict[str, Any]:
    """
    Optimize Pitch and TSR to maximize power.

    Uses differential evolution (global) followed by L-BFGS-B (local polish).

    Args:
        wind_speed: Wind speed in m/s.
        radius:     Rotor radius in meters.

    Returns:
        Dictionary with optimal parameters, max power, convergence trace,
        and optimizer metadata.
    """
    convergence_trace: List[Dict[str, float]] = []
    eval_count = 0

    def objective(x: np.ndarray) -> float:
        nonlocal eval_count
        pitch, tsr = x
        power = compute_power(wind_speed, radius, tsr, pitch)
        power_val = float(power)
        eval_count += 1

        # Sample convergence trace (every 5th eval to avoid huge traces)
        if eval_count % 5 == 1 or eval_count <= 10:
            convergence_trace.append({
                "pitch": round(float(pitch), 4),
                "tsr": round(float(tsr), 4),
                "power": power_val,
            })

        return -power_val  # Negate for minimization

    # Bounds: Pitch [-5, 20], TSR [2, 15] — wider for proper exploration
    bounds = [(-5.0, 20.0), (2.0, 15.0)]

    logger.info(
        f"Starting optimization: wind_speed={wind_speed}, radius={radius}"
    )

    # Stage 1: Global search with differential evolution
    de_result = differential_evolution(
        objective,
        bounds=bounds,
        seed=42,
        maxiter=50,
        tol=1e-8,
        polish=False,      # We'll do our own polish
        strategy='best1bin',
        popsize=15,
    )

    # Stage 2: Local polish with L-BFGS-B starting from DE's best
    local_result = minimize(
        objective,
        de_result.x,
        bounds=bounds,
        method="L-BFGS-B",
        options={"maxiter": 100, "ftol": 1e-12},
    )

    # Use whichever is better
    if local_result.fun < de_result.fun:
        best = local_result
    else:
        best = de_result

    opt_pitch = float(best.x[0])
    opt_tsr = float(best.x[1])
    max_power = float(-best.fun)

    # Sort trace by power ascending (shows convergence progression)
    convergence_trace.sort(key=lambda p: p["power"])
    # Keep only the top progression (last N unique power levels)
    seen = set()
    unique_trace = []
    for pt in convergence_trace:
        key = round(pt["power"], 0)
        if key not in seen:
            seen.add(key)
            unique_trace.append(pt)
    # Take spread: first, some middle, and last points
    if len(unique_trace) > 20:
        indices = list(range(0, len(unique_trace), max(1, len(unique_trace) // 20)))
        if len(unique_trace) - 1 not in indices:
            indices.append(len(unique_trace) - 1)
        unique_trace = [unique_trace[i] for i in indices]

    total_evals = eval_count
    n_iters = getattr(de_result, 'nit', 0) + getattr(local_result, 'nit', 0)

    logger.info(
        f"Optimization complete: pitch={opt_pitch:.2f}, tsr={opt_tsr:.2f}, "
        f"max_power={max_power:.0f}W, evals={total_evals}"
    )

    return {
        "pitch": opt_pitch,
        "tsr": opt_tsr,
        "max_power": max_power,
        "success": bool(best.success),
        "message": str(best.message) if hasattr(best, 'message') else "Optimization converged.",
        "convergence_trace": unique_trace,
        "n_iterations": n_iters,
        "n_function_evals": total_evals,
    }
