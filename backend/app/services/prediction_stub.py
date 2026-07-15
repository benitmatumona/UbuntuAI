def predict_next_day_usage(readings: list[float]) -> float:
    """Weighted average of the last two readings — heavier weight on the most recent."""
    if not readings:
        return 0.0
    if len(readings) == 1:
        return round(readings[0], 2)
    last, prev = readings[-1], readings[-2]
    return round((last * 0.7) + (prev * 0.3), 2)


def predict_usage(readings: list[float]) -> dict:
    """Rule-based forecast + confidence score. This is the Day 1-2 stand-in for
    the real Prediction Agent (Phase 1) — same output shape, so swapping the
    implementation later doesn't require touching any caller."""
    if not readings:
        return {"prediction": 0.0, "confidence": 0.0}

    prediction = predict_next_day_usage(readings)

    avg = sum(readings) / len(readings)
    variance = sum((x - avg) ** 2 for x in readings) / len(readings)
    confidence = max(0.0, min(1.0, 1 - (variance / 100)))

    return {"prediction": prediction, "confidence": round(confidence, 2)}
