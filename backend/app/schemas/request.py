"""
Pydantic v2 request schemas.

All API inputs pass through these models, ensuring type safety
and physical-range enforcement before any computation.
"""
from pydantic import BaseModel, Field
from typing import Literal, Optional


class PredictRequest(BaseModel):
    """Input for power prediction."""
    wind_speed: float = Field(..., ge=3.0, le=25.0, description="Wind speed in m/s")
    pitch: float = Field(..., ge=-2.0, le=15.0, description="Pitch angle in degrees")
    radius: float = Field(..., ge=30.0, le=80.0, description="Rotor radius in meters")
    tsr: float = Field(..., ge=4.0, le=10.0, description="Tip Speed Ratio")
    mode: Literal["physics", "ml"] = Field(
        default="physics", description="Prediction engine"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "wind_speed": 12.0,
                    "pitch": 2.0,
                    "radius": 50.0,
                    "tsr": 7.0,
                    "mode": "physics",
                }
            ]
        }
    }


class OptimizeRequest(BaseModel):
    """Input for rotor optimization."""
    wind_speed: float = Field(..., ge=3.0, le=25.0, description="Wind speed in m/s")
    radius: float = Field(..., ge=30.0, le=80.0, description="Rotor radius in meters")


class DiagnosticsRequest(BaseModel):
    """Input for diagnostics / uncertainty analysis."""
    wind_speed: float = Field(..., ge=3.0, le=25.0, description="Wind speed in m/s")
    pitch: float = Field(..., ge=-2.0, le=15.0, description="Pitch angle in degrees")
    radius: float = Field(..., ge=30.0, le=80.0, description="Rotor radius in meters")
    tsr: float = Field(..., ge=4.0, le=10.0, description="Tip Speed Ratio")
    include_power_curve: bool = Field(
        default=True, description="Include power curve data points"
    )


class TrainRequest(BaseModel):
    """Optional config for model training."""
    n_samples: int = Field(default=10000, ge=100, le=100000, description="Samples")
    noise_level: float = Field(default=0.05, ge=0.0, le=0.5, description="Noise fraction")
    model_type: Literal["rf", "gb"] = Field(default="rf", description="Model type")
