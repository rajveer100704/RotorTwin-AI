"""
Ensemble-based Uncertainty Estimator.

Trains multiple RandomForest instances with different seeds to
produce mean predictions and confidence intervals.

NOTE: Core logic migrated AS-IS from the original prototype.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from typing import Tuple

from app.core.logging import get_logger

logger = get_logger(__name__)


class UncertaintyEstimator:
    """Ensemble of RandomForest models for uncertainty quantification."""

    def __init__(self, n_estimators: int = 10, base_estimators: int = 50):
        """
        Args:
            n_estimators:   Number of models in the ensemble.
            base_estimators: Number of trees per model.
        """
        self.n_estimators = n_estimators
        self.models = [
            RandomForestRegressor(n_estimators=base_estimators, random_state=i)
            for i in range(n_estimators)
        ]
        logger.info(
            f"UncertaintyEstimator initialized: {n_estimators} models × "
            f"{base_estimators} trees"
        )

    def train(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Train the full ensemble."""
        logger.info(f"Training uncertainty ensemble on {len(X)} samples...")
        for i, model in enumerate(self.models):
            model.fit(X, y)
        logger.info("Uncertainty ensemble training complete.")

    def predict_uncertainty(
        self, X: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict mean and standard deviation across the ensemble.

        Returns:
            (mean_prediction, std_prediction)
        """
        all_preds = np.array([model.predict(X) for model in self.models])
        mean_pred = np.mean(all_preds, axis=0)
        std_pred = np.std(all_preds, axis=0)
        return mean_pred, std_pred

    def confidence_interval(
        self,
        mean: np.ndarray,
        std: np.ndarray,
        confidence: float = 0.95,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute confidence intervals assuming Gaussian distribution.

        Args:
            mean:       Mean predictions.
            std:        Standard deviations.
            confidence: Confidence level (default 0.95).

        Returns:
            (lower_bound, upper_bound)
        """
        z_map = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}
        z_score = z_map.get(confidence, 1.96)

        lower = mean - z_score * std
        upper = mean + z_score * std
        return lower, upper
