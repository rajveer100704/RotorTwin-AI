"""
Custom exception hierarchy for RotorTwin AI.

All domain-specific errors inherit from RotorTwinError,
allowing centralized exception handling in the FastAPI layer.
"""


class RotorTwinError(Exception):
    """Base exception for all RotorTwin errors."""

    def __init__(self, message: str, detail: str = ""):
        self.message = message
        self.detail = detail
        super().__init__(self.message)


class ModelNotTrainedError(RotorTwinError):
    """Raised when ML model inference is attempted without training."""

    def __init__(self):
        super().__init__(
            message="ML model not trained",
            detail="No trained model found. Call POST /train first.",
        )


class OptimizationFailedError(RotorTwinError):
    """Raised when scipy optimizer fails to converge."""

    def __init__(self, reason: str):
        super().__init__(
            message="Optimization failed",
            detail=f"The optimizer did not converge: {reason}",
        )


class ValidationError(RotorTwinError):
    """Raised for domain-specific validation failures beyond Pydantic."""

    def __init__(self, field: str, reason: str):
        super().__init__(
            message=f"Validation error on '{field}'",
            detail=reason,
        )
