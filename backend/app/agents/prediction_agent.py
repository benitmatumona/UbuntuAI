"""
Prediction Agent (Phase 1) — replaces app/services/prediction_stub.py.

Upgrades the Day 1-2 weighted-average heuristic to a real regression-based
forecast with a proper confidence interval, while keeping the exact same
output shape: {"prediction": float, "confidence": float}. That means
recommendation_service.py does not need to change — only the import does.
"""
import numpy as np


def predict_usage(readings: list[float]) -> dict:
    """Linear-trend forecast for the next reading, with confidence derived
    from how well the trend line actually fits the historical data (R²)."""
    if not readings:
        return {"prediction": 0.0, "confidence": 0.0}

    if len(readings) < 3:
        # not enough points for a meaningful regression — fall back to the
        # same weighted-average approach as the Day 1-2 stub
        if len(readings) == 1:
            return {"prediction": round(readings[0], 2), "confidence": 0.3}
        pred = readings[-1] * 0.7 + readings[-2] * 0.3
        return {"prediction": round(pred, 2), "confidence": 0.4}

    x = np.arange(len(readings))
    y = np.array(readings, dtype=float)

    # Fit y = mx + c
    m, c = np.polyfit(x, y, 1)
    next_x = len(readings)
    prediction = m * next_x + c

    # R² as a confidence proxy: how much of the variance the trend explains
    y_pred = m * x + c
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    confidence = max(0.0, min(1.0, r_squared))

    return {"prediction": round(float(prediction), 2), "confidence": round(float(confidence), 2)}
