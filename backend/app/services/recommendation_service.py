import logging
from sqlalchemy.orm import Session
from app.models.household import Household
from app.models.usage_reading import UsageReading
from app.models.recommendation import Recommendation
from app.models.waste_classification import WasteClassification
from app.agents.orchestration import run_recommendation_graph
from app.services.waste_classifier_stub import classify_waste, disposal_guidance
# Day 1-2 fallback stubs are still available at:
#   app.services.prediction_stub.predict_usage (rule-based weighted average)
#   app.services.waste_classifier_stub.classify_waste (keyword lookup, still used for waste)
# Phase 1 agents (called by the graph, not directly, as of Phase 3):
#   app.agents.prediction_agent, app.agents.knowledge_agent, app.agents.recommendation_agent

logger = logging.getLogger("ubuntuai.recommendations")


def _readings_for(db: Session, household_id: int, reading_type: str) -> list[float]:
    rows = (
        db.query(UsageReading)
        .filter(
            UsageReading.household_id == household_id,
            UsageReading.reading_type == reading_type,
        )
        .order_by(UsageReading.recorded_at.asc())
        .all()
    )
    return [r.value for r in rows]


def generate_recommendations(db: Session, household_id: int) -> list[Recommendation] | None:
    """Builds fresh recommendations for a household from its real usage history.
    Phase 3: electricity/water recommendations now run through the LangGraph
    orchestration (Knowledge -> Prediction -> Recommendation nodes) instead of
    calling each agent directly — see app/agents/orchestration.py."""
    household = db.query(Household).filter(Household.id == household_id).first()
    if not household:
        return None

    new_recs = []

    for reading_type, unit, label in [
        ("electricity", "kWh", "electricity"),
        ("water", "kL", "water"),
    ]:
        readings = _readings_for(db, household_id, reading_type)
        if not readings:
            continue

        final_state = run_recommendation_graph(
            db=db,
            household_id=household_id,
            category=label,
            unit=unit,
            zone=household.zone_name or "unknown",
            readings=readings,
        )
        logger.info("recommendation graph trace (%s): %s", label, final_state["trace"])

        rec = Recommendation(
            household_id=household_id,
            category=label,
            recommendation_text=final_state["recommendation_text"],
            confidence_score=final_state["confidence"],
            evidence_source=final_state["evidence_source"],
        )
        db.add(rec)
        new_recs.append(rec)

    # Waste recommendation is item-based rather than usage-based, so it
    # doesn't go through the usage-forecasting graph above — demo with a
    # fixed sample item until the frontend passes a real classified item
    # (Phase 4: CV Agent image upload).
    # Phase 4: use the household's most recent real photo classification if
    # one exists (via POST /waste/classify); otherwise fall back to the
    # Phase 1-3 demo item so this section still works before anyone's
    # uploaded a photo.
    latest_classification = (
        db.query(WasteClassification)
        .filter(WasteClassification.household_id == household_id)
        .order_by(WasteClassification.created_at.desc())
        .first()
    )
    if latest_classification:
        waste_category = latest_classification.category
        evidence_source = (
            f"Photo classified via {latest_classification.source.replace('_', ' ')}"
            + (f" (confidence {latest_classification.confidence:.2f})" if latest_classification.confidence else "")
        )
    else:
        waste_category = classify_waste("plastic bottle")
        evidence_source = "Rule-based waste classifier (PETCO category guidelines) — demo item, no photo uploaded yet"

    waste_rec = Recommendation(
        household_id=household_id,
        category="waste",
        recommendation_text=disposal_guidance(waste_category),
        confidence_score=latest_classification.confidence if latest_classification and latest_classification.confidence else 0.75,
        evidence_source=evidence_source,
    )
    db.add(waste_rec)
    new_recs.append(waste_rec)

    db.commit()
    for rec in new_recs:
        db.refresh(rec)

    return new_recs


def submit_feedback(db: Session, recommendation_id: int, feedback: str):
    rec = db.query(Recommendation).filter(Recommendation.id == recommendation_id).first()
    if not rec:
        return None
    rec.user_feedback = feedback
    db.commit()
    db.refresh(rec)
    return rec
