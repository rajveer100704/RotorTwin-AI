"""
ML Surrogate Model service.

Wraps scikit-learn RandomForest / GradientBoosting regressors
as fast surrogates for the physics model.

NOTE: Core ML logic is migrated AS-IS from the original prototype.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
from typing import Dict, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)


class MLSurrogateModel:
    """Scikit-learn based surrogate for physics power predictions."""

    def __init__(
        self,
        model_type: str = "rf",
        n_estimators: int = 100,
        random_state: int = 42,
    ):
        """
        Initialize the ML Surrogate Model.

        Args:
            model_type:    'rf' for RandomForest, 'gb' for GradientBoosting.
            n_estimators:  Number of trees.
            random_state:  Random seed for reproducibility.

        Raises:
            ValueError: If model_type is not 'rf' or 'gb'.
        """
        self.model_type = model_type
        self.n_estimators = n_estimators
        self.random_state = random_state
        self.model = None

        if model_type == "rf":
            self.model = RandomForestRegressor(
                n_estimators=n_estimators, random_state=random_state
            )
        elif model_type == "gb":
            self.model = GradientBoostingRegressor(
                n_estimators=n_estimators, random_state=random_state
            )
        else:
            raise ValueError("Invalid model_type. Choose 'rf' or 'gb'.")

        logger.info(
            f"MLSurrogateModel initialized: type={model_type}, "
            f"n_estimators={n_estimators}"
        )

    def train(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, float]:
        """
        Train the model and return evaluation metrics.

        Args:
            X: Features (wind_speed, pitch, radius, tsr).
            y: Target (power).

        Returns:
            Dictionary containing MAE, RMSE, R².
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        logger.info(f"Training {self.model_type} on {len(X_train)} samples...")
        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)

        metrics = {
            "mae": float(mean_absolute_error(y_test, y_pred)),
            "rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
            "r2": float(r2_score(y_test, y_pred)),
        }

        logger.info(
            f"Training complete: MAE={metrics['mae']:.2f}, "
            f"RMSE={metrics['rmse']:.2f}, R²={metrics['r2']:.4f}"
        )
        return metrics

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict power using the trained model.

        Args:
            X: Features DataFrame.

        Returns:
            Predicted power array.

        Raises:
            ValueError: If model has not been trained.
        """
        if self.model is None:
            raise ValueError("Model has not been trained yet.")
        return self.model.predict(X)

    def save(self, filepath: str) -> None:
        """Serialize the trained model to disk."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self.model, filepath)
        logger.info(f"Model saved to {filepath}")

    def load(self, filepath: str) -> None:
        """Deserialize a trained model from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        self.model = joblib.load(filepath)
        logger.info(f"Model loaded from {filepath}")
