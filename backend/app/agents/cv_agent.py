"""
Computer Vision Agent (Phase 1) — replaces app/services/waste_classifier_stub.py
for image-based waste classification, using YOLOv11 (ultralytics).

Usage requires a trained/fine-tuned weights file (e.g. a waste-classification
checkpoint) at the path in WASTE_MODEL_PATH. Until your team trains or sources
one, this automatically falls back to the Day 1-2 keyword classifier so the
rest of the app keeps working.

Install: pip install ultralytics
"""
import os
from app.services.waste_classifier_stub import classify_waste as _keyword_fallback

WASTE_MODEL_PATH = os.getenv("WASTE_MODEL_PATH", "")

_model = None
_model_load_attempted = False


def _get_model():
    global _model, _model_load_attempted
    if _model_load_attempted:
        return _model
    _model_load_attempted = True

    if not WASTE_MODEL_PATH or not os.path.exists(WASTE_MODEL_PATH):
        return None

    try:
        from ultralytics import YOLO
        _model = YOLO(WASTE_MODEL_PATH)
    except Exception:
        _model = None

    return _model


def classify_waste_image(image_path: str, original_filename: str | None = None) -> dict:
    """Returns {"category": str, "source": "cv_model"|"fallback_keyword", "confidence": float|None}.
    `original_filename` is used only for the keyword fallback (the caller's
    temp file path is usually a random UUID name, not the user's filename)."""
    model = _get_model()
    if model is None:
        # No trained model configured — fall back to keyword classifier
        # applied to the original filename as a rough stand-in.
        fallback_name = original_filename or os.path.basename(image_path)
        category = _keyword_fallback(fallback_name)
        return {"category": category, "source": "fallback_keyword", "confidence": None}

    try:
        results = model.predict(source=image_path, verbose=False)
        top1 = int(results[0].probs.top1)
        category = results[0].names[top1]
        confidence = float(results[0].probs.top1conf)
        return {"category": category, "source": "cv_model", "confidence": confidence}
    except Exception:
        fallback_name = original_filename or os.path.basename(image_path)
        category = _keyword_fallback(fallback_name)
        return {"category": category, "source": "fallback_keyword", "confidence": None}
