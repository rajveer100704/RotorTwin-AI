"""
Training endpoint.

Generates synthetic data, trains the ML surrogate and uncertainty estimator,
and optionally logs the experiment to MLflow.
"""
import os
import socket
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from urllib.parse import urlparse
from fastapi import APIRouter

from app.schemas.request import TrainRequest
from app.schemas.response import TrainResponse
from app.services.ml_model import MLSurrogateModel
from app.services.uncertainty import UncertaintyEstimator
from app.services.physics_model import compute_power
from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["Training"])


def _generate_dataset(n_samples: int, noise_level: float, save_path: str) -> pd.DataFrame:
    """
    Generate synthetic rotor performance dataset.

    Mirrors the original dataset_generator logic.
    """
    np.random.seed(42)

    wind_speed = np.random.uniform(3, 25, n_samples)
    pitch = np.random.uniform(-2, 15, n_samples)
    radius = np.random.uniform(30, 80, n_samples)
    tsr = np.random.uniform(4, 10, n_samples)

    power_clean = np.array([
        compute_power(w, r, t, p)
        for w, r, t, p in zip(wind_speed, radius, tsr, pitch)
    ])

    # Add Gaussian noise
    noise = np.random.normal(0, noise_level * np.abs(power_clean))
    power_noisy = power_clean + noise

    df = pd.DataFrame({
        "wind_speed": wind_speed,
        "pitch": pitch,
        "radius": radius,
        "tsr": tsr,
        "power_clean": power_clean,
        "power_noisy": power_noisy,
    })

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False)
    logger.info(f"Dataset saved: {n_samples} samples -> {save_path}")

    return df


def _is_mlflow_reachable(uri: str) -> bool:
    """Quick socket probe to test MLflow connectivity."""
    try:
        parsed = urlparse(uri)
        host = parsed.hostname or "localhost"
        port = parsed.port or 5000
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False


@router.post("/train", response_model=TrainResponse)
def train_model(req: TrainRequest = TrainRequest()):
    """
    Generate data, train the ML surrogate + uncertainty estimator,
    and optionally log to MLflow.
    """
    import app.main as main_module
    settings = get_settings()

    # Generate dataset
    df = _generate_dataset(req.n_samples, req.noise_level, str(settings.DATASET_PATH))

    # Train model
    X = df[["wind_speed", "pitch", "radius", "tsr"]]
    y = df["power_noisy"]

    model = MLSurrogateModel(model_type=req.model_type)
    metrics = model.train(X, y)
    model.save(str(settings.MODEL_PATH))

    # Train uncertainty estimator (so diagnostics + power curve CI work immediately)
    ue = UncertaintyEstimator(n_estimators=5, base_estimators=20)
    ue.train(X, y)
    logger.info("Uncertainty estimator trained and ready.")

    # Update global model references
    main_module.ml_model = model
    main_module.ue_model = ue

    # MLflow logging — ONLY if MLflow is actually reachable (skip entirely if not)
    mlflow_run_id = None
    if _is_mlflow_reachable(settings.MLFLOW_TRACKING_URI):
        try:
            import mlflow
            mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
            mlflow.set_experiment(settings.MLFLOW_EXPERIMENT_NAME)

            with mlflow.start_run() as run:
                mlflow.log_params({
                    "model_type": req.model_type,
                    "n_samples": req.n_samples,
                    "noise_level": req.noise_level,
                    "n_estimators": model.n_estimators,
                })
                mlflow.log_metrics(metrics)
                mlflow.sklearn.log_model(model.model, "model")
                mlflow_run_id = run.info.run_id

            logger.info(f"MLflow run logged: {mlflow_run_id}")
        except Exception as e:
            logger.warning(f"MLflow logging skipped: {e}")
    else:
        logger.info("MLflow not reachable — skipping experiment logging.")

    return TrainResponse(
        status="success",
        model_type=req.model_type,
        n_samples=req.n_samples,
        metrics=metrics,
        mlflow_run_id=mlflow_run_id,
        timestamp=datetime.now(timezone.utc),
    )
