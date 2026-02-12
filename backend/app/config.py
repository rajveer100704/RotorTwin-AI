"""
Application configuration using Pydantic Settings.

All environment variables are loaded here with sensible defaults.
Override via .env file or OS-level environment variables.
"""
from pydantic_settings import BaseSettings
from pathlib import Path
from functools import lru_cache


class Settings(BaseSettings):
    """Central configuration for the RotorTwin AI backend."""

    # ── Application ──
    APP_NAME: str = "RotorTwin AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ── Server ──
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ── Paths ──
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    MODEL_PATH: Path = DATA_DIR / "rf_model.pkl"
    DATASET_PATH: Path = DATA_DIR / "rotor_performance_db.csv"

    # ── MLflow ──
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"
    MLFLOW_EXPERIMENT_NAME: str = "rotor-twin-training"

    # ── Model Defaults ──
    DEFAULT_N_ESTIMATORS: int = 100
    DEFAULT_N_SAMPLES: int = 10000
    DEFAULT_NOISE_LEVEL: float = 0.05

    # ── Physics Constants ──
    AIR_DENSITY: float = 1.225  # kg/m³

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    """Cached singleton for application settings."""
    return Settings()
