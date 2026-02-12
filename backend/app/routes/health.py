"""
Health and model info endpoints.

System status checks for monitoring and the frontend health indicator.
"""
import os
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse
from fastapi import APIRouter

from app.schemas.response import HealthResponse, ModelInfoResponse
from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["System"])


def _get_ml_model():
    from app.main import ml_model
    return ml_model


def _get_ue_model():
    from app.main import ue_model
    return ue_model


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Check API health, model status, and external service connectivity."""
    settings = get_settings()

    # Lightweight socket probe for MLflow (1-second timeout)
    mlflow_ok = False
    try:
        parsed = urlparse(settings.MLFLOW_TRACKING_URI)
        host = parsed.hostname or "localhost"
        port = parsed.port or 5000
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((host, port))
        sock.close()
        mlflow_ok = (result == 0)
    except Exception:
        pass

    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        model_loaded=_get_ml_model() is not None,
        uncertainty_ready=_get_ue_model() is not None,
        mlflow_connected=mlflow_ok,
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/model-info", response_model=ModelInfoResponse)
def model_info():
    """Get current model metadata."""
    settings = get_settings()

    model = _get_ml_model()
    is_trained = model is not None

    return ModelInfoResponse(
        model_type="rf" if model and hasattr(model, 'model_type') else "unknown",
        n_estimators=settings.DEFAULT_N_ESTIMATORS,
        is_trained=is_trained,
        model_path=str(settings.MODEL_PATH),
        dataset_path=str(settings.DATASET_PATH),
        dataset_exists=os.path.exists(settings.DATASET_PATH),
        timestamp=datetime.now(timezone.utc),
    )
