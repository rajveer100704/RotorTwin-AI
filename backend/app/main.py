"""
RotorTwin AI — FastAPI Application Entry Point.

Wires up all routers, middleware, exception handlers,
and lifecycle events (model loading on startup).
"""
import os
import sys
import pandas as pd
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.core.logging import get_logger
from app.core.exceptions import RotorTwinError
from app.services.ml_model import MLSurrogateModel
from app.services.uncertainty import UncertaintyEstimator

from app.routes.predict import router as predict_router
from app.routes.optimize import router as optimize_router
from app.routes.diagnostics import router as diagnostics_router
from app.routes.health import router as health_router
from app.routes.train import router as train_router
from app.routes.model_stats import router as model_stats_router

logger = get_logger(__name__)

# ── Global model singletons ──
ml_model: Optional[MLSurrogateModel] = None
ue_model: Optional[UncertaintyEstimator] = None


def _load_models() -> None:
    """Load existing models from disk if available."""
    global ml_model, ue_model
    settings = get_settings()

    # ML surrogate
    model_path = str(settings.MODEL_PATH)
    if os.path.exists(model_path):
        try:
            ml_model = MLSurrogateModel()
            ml_model.load(model_path)
            logger.info("ML surrogate model loaded successfully.")
        except Exception as e:
            logger.warning(f"Failed to load ML model: {e}")
            ml_model = None

    # Uncertainty estimator
    dataset_path = str(settings.DATASET_PATH)
    if os.path.exists(dataset_path):
        try:
            df = pd.read_csv(dataset_path)
            ue_model = UncertaintyEstimator(n_estimators=5, base_estimators=10)
            ue_model.train(
                df[["wind_speed", "pitch", "radius", "tsr"]],
                df["power_noisy"],
            )
            logger.info("Uncertainty estimator trained and ready.")
        except Exception as e:
            logger.warning(f"Failed to load uncertainty model: {e}")
            ue_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: load models on startup."""
    logger.info("RotorTwin AI starting up...")
    _load_models()
    logger.info("Startup complete.")
    yield
    logger.info("RotorTwin AI shutting down.")


# ── Create application ──
settings = get_settings()

app = FastAPI(
    title="RotorTwin AI — Digital Twin API",
    description=(
        "Industrial wind turbine digital twin platform. "
        "Physics-based (BEM) and ML surrogate predictions, "
        "optimization, uncertainty quantification, and MLflow tracking."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Exception handler ──
@app.exception_handler(RotorTwinError)
async def rotor_twin_error_handler(request: Request, exc: RotorTwinError):
    """Centralized handler for all domain exceptions."""
    return JSONResponse(
        status_code=400,
        content={
            "error": exc.message,
            "detail": exc.detail,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


# ── Register routers ──
app.include_router(predict_router)
app.include_router(optimize_router)
app.include_router(diagnostics_router)
app.include_router(health_router)
app.include_router(train_router)
app.include_router(train_router)
app.include_router(model_stats_router)


# ── Root endpoint ──
@app.get("/")
def read_root():
    """Root endpoint to verify API is running."""
    return {
        "message": "Welcome to RotorTwin AI API",
        "docs": "/docs",
        "status": "running",
        "version": settings.APP_VERSION,
    }
