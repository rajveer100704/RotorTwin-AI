"""
Pydantic v2 response schemas.

Structured output models for all API endpoints.
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class PredictResponse(BaseModel):
    """Prediction result."""
    power_watts: float
    power_mw: float
    cp: float
    swept_area_m2: float
    mode: str
    wind_speed: float
    pitch: float
    radius: float
    tsr: float
    timestamp: datetime


class ConvergencePoint(BaseModel):
    """Single point in the optimization convergence trace."""
    pitch: float
    tsr: float
    power: float


class OptimizeResponse(BaseModel):
    """Optimization result with convergence trace."""
    optimal_pitch: float
    optimal_tsr: float
    max_power_watts: float
    max_power_mw: float
    current_power_watts: float
    current_power_mw: float
    improvement_watts: float
    improvement_mw: float
    improvement_percent: float
    success: bool
    message: str
    n_iterations: int
    n_function_evals: int
    convergence_trace: List[ConvergencePoint]
    wind_speed: float
    radius: float
    timestamp: datetime


class PowerCurvePoint(BaseModel):
    """Single data point for the power curve."""
    wind_speed: float
    physics_power_mw: float
    ml_mean_mw: Optional[float] = None
    ci_lower_mw: Optional[float] = None
    ci_upper_mw: Optional[float] = None


class DiagnosticsResponse(BaseModel):
    """Diagnostics / uncertainty analysis result."""
    physics_power_watts: float
    physics_power_mw: float
    ml_mean_watts: Optional[float] = None
    ml_mean_mw: Optional[float] = None
    ml_std_watts: Optional[float] = None
    ci_lower_watts: Optional[float] = None
    ci_upper_watts: Optional[float] = None
    ci_lower_mw: Optional[float] = None
    ci_upper_mw: Optional[float] = None
    error_percent: Optional[float] = None
    confidence_level: float = 0.95
    power_curve: Optional[List[PowerCurvePoint]] = None
    timestamp: datetime


class HealthResponse(BaseModel):
    """System health check."""
    status: str
    version: str
    model_loaded: bool
    uncertainty_ready: bool
    mlflow_connected: bool
    timestamp: datetime


class ModelInfoResponse(BaseModel):
    """Model metadata."""
    model_type: str
    n_estimators: int
    is_trained: bool
    model_path: str
    dataset_path: str
    dataset_exists: bool
    timestamp: datetime


class TrainResponse(BaseModel):
    """Training result."""
    status: str
    model_type: str
    n_samples: int
    metrics: Dict[str, float]
    mlflow_run_id: Optional[str] = None
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Standard error envelope."""
    error: str
    detail: str
    timestamp: datetime


class DriftFeature(BaseModel):
    """Feature distribution + PSI score for drift detection."""
    feature: str
    psi: float
    bins: List[float]
    reference_density: List[float]
    current_density: List[float]


class CalibrationBin(BaseModel):
    """Calibration bin: predicted vs actual quantile."""
    predicted_mean: float
    actual_mean: float
    count: int


class ModelStatsResponse(BaseModel):
    """Drift detection + calibration data for monitoring charts."""
    drift_features: List[DriftFeature]
    overall_drift: float
    drift_status: str  # "stable", "warning", "drifted"
    calibration_bins: List[CalibrationBin]
    calibration_points_predicted: List[float]
    calibration_points_actual: List[float]
    r2_calibration: float
    timestamp: datetime
