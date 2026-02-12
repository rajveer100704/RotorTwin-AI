"""
Physics-based wind turbine power model.

Implements Blade Element Momentum (BEM) theory approximations for
computing rotor swept area, power coefficient (Cp), and aerodynamic power.

NOTE: This module is migrated AS-IS from the original prototype.
      The mathematics have NOT been altered.
"""
import numpy as np
from typing import Union

from app.core.logging import get_logger

logger = get_logger(__name__)


def compute_swept_area(radius: float) -> float:
    """
    Compute the swept area of the rotor.

    Args:
        radius: Radius of the rotor in meters.

    Returns:
        Swept area in square meters.
    """
    return np.pi * radius**2


def compute_cp(
    tsr: Union[float, np.ndarray],
    pitch: Union[float, np.ndarray],
) -> Union[float, np.ndarray]:
    """
    Compute the Power Coefficient (Cp) based on TSR and Pitch.

    Uses a simplified empirical formula:
        Cp = c1 * (c2/λi - c3·β - c4) * exp(-c5/λi) + c6·λ
    where:
        1/λi = 1/(λ + 0.08·β) - 0.035/(β³ + 1)

    Args:
        tsr:   Tip Speed Ratio (λ).
        pitch: Pitch angle in degrees (β).

    Returns:
        Power Coefficient (Cp), clamped to [0, 0.59] (Betz limit).
    """
    # Empirical constants (generic modern turbine)
    c1, c2, c3, c4, c5, c6 = 0.5176, 116, 0.4, 5, 21, 0.0068

    denom1 = tsr + 0.08 * pitch
    denom2 = pitch**3 + 1

    inv_lambda_i = (1 / (denom1 + 1e-6)) - (0.035 / (denom2 + 1e-6))

    cp = c1 * (c2 * inv_lambda_i - c3 * pitch - c4) * np.exp(-c5 * inv_lambda_i) + c6 * tsr

    # Clamp to physical bounds
    if isinstance(cp, np.ndarray):
        cp[cp < 0] = 0
        cp[cp > 0.59] = 0.59
    else:
        cp = max(0.0, min(cp, 0.59))

    return cp


def compute_power(
    wind_speed: Union[float, np.ndarray],
    radius: float,
    tsr: Union[float, np.ndarray],
    pitch: Union[float, np.ndarray],
    rho: float = 1.225,
) -> Union[float, np.ndarray]:
    """
    Compute the aerodynamic power of the wind turbine.

        P = 0.5 · ρ · A · V³ · Cp

    Args:
        wind_speed: Wind speed in m/s.
        radius:     Rotor radius in meters.
        tsr:        Tip Speed Ratio.
        pitch:      Pitch angle in degrees.
        rho:        Air density in kg/m³ (default 1.225).

    Returns:
        Power in Watts.
    """
    area = compute_swept_area(radius)
    cp = compute_cp(tsr, pitch)

    power = 0.5 * rho * area * (wind_speed**3) * cp
    return power
