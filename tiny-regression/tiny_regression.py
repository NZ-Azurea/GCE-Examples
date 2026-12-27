"""Deterministic CPU linear regression; no downloads or third-party packages."""
import math
from typing import NamedTuple

from gce_runtime import report_metric, report_view


class Fit(NamedTuple):
    slope: float
    intercept: float
    mse: float


def train(epochs: int = 80, learning_rate: float = 0.1) -> Fit:
    if not 1 <= epochs <= 1000:
        raise ValueError("epochs must be between 1 and 1000")
    if not math.isfinite(learning_rate) or not 0 < learning_rate <= 0.5:
        raise ValueError("learning_rate must be finite and between 0 and 0.5")
    # Balanced deterministic noise keeps the example repeatable without a dataset.
    samples = [(i / 10, 2 * i / 10 + 1 + (0.05 if i % 2 else -0.05)) for i in range(-20, 21)]
    slope = intercept = 0.0
    for epoch in range(1, epochs + 1):
        errors = [(x, slope * x + intercept - target) for x, target in samples]
        slope -= learning_rate * 2 * sum(x * error for x, error in errors) / len(samples)
        intercept -= learning_rate * 2 * sum(error for _, error in errors) / len(samples)
        mse = sum((slope * x + intercept - target) ** 2 for x, target in samples) / len(samples)
        report_metric("loss", epoch, mse)
        print(f"epoch {epoch}/{epochs}: MSE={mse:.6f}", flush=True)
    submitted = report_view(
        "predictions",
        {"id": "gce.ui.visualizer.matrix", "version": "0.1.0"},
        {"rows": len(samples), "columns": 3,
         "values": [value for x, target in samples for value in (x, target, slope * x + intercept)]},
        data_contract={"id": "gce.ui.matrix_data", "version": "0.1.0"},
    )
    if not submitted["submitted"]:
        print(f"Prediction view unavailable: {submitted['diagnostic']['message']}", flush=True)
    print(f"learned y = {slope:.6f} x + {intercept:.6f}", flush=True)
    return Fit(slope, intercept, mse)
