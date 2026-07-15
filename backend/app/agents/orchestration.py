"""
Phase 3 — LangGraph orchestration.

Converts the per-request agent calls (Knowledge -> Prediction -> Recommendation)
from plain sequential function calls into an actual LangGraph StateGraph with
shared state and a visible execution trace. This doesn't change *what* runs —
it changes *how it's wired*, so it's easy to later add conditional edges
(e.g. skip the Knowledge node if the store is empty) or swap in a real
Research-Agent-in-the-loop node without touching recommendation_service.py.

The Research Agent isn't a node here on purpose: it runs on its own schedule
(scripts/seed_knowledge.py or a cron/Azure Function trigger), not once per
recommendation request — embedding fresh data on every user click would be
slow and wasteful. The graph only reads what Research/Knowledge already
prepared.
"""
from typing import TypedDict
from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, END

from app.agents.knowledge_agent import retrieve_relevant
from app.agents.prediction_agent import predict_usage
from app.agents.recommendation_agent import generate_recommendation_text


class RecommendationState(TypedDict):
    db: Session
    household_id: int
    category: str
    unit: str
    zone: str
    readings: list[float]
    n_readings: int
    evidence_chunks: list[str]
    prediction: float
    confidence: float
    recommendation_text: str
    evidence_source: str
    trace: list[str]


def knowledge_node(state: RecommendationState) -> RecommendationState:
    """Retrieves the most relevant stored evidence for this household's
    category + zone via the Knowledge Agent (pgvector similarity search)."""
    chunks = retrieve_relevant(
        state["db"],
        query=f"{state['category']} usage cost {state['zone']}",
        top_k=2,
    )
    state["evidence_chunks"] = [c.content for c in chunks]
    state["trace"].append(f"knowledge_node: retrieved {len(chunks)} chunk(s)")
    return state


def prediction_node(state: RecommendationState) -> RecommendationState:
    """Forecasts tomorrow's usage via the Prediction Agent (regression)."""
    result = predict_usage(state["readings"])
    state["prediction"] = result["prediction"]
    state["confidence"] = result["confidence"]
    state["trace"].append(
        f"prediction_node: predicted {result['prediction']} (confidence {result['confidence']})"
    )
    return state


def recommendation_node(state: RecommendationState) -> RecommendationState:
    """Generates the final recommendation text via the Recommendation Agent
    (LLM-backed, with automatic rule-based fallback), grounded in whatever
    the Knowledge node retrieved."""
    text = generate_recommendation_text(
        category=state["category"],
        unit=state["unit"],
        prediction=state["prediction"],
        confidence=state["confidence"],
        n_readings=state["n_readings"],
        zone=state["zone"],
        evidence_chunks=state["evidence_chunks"],
    )
    state["recommendation_text"] = text
    state["evidence_source"] = (
        state["evidence_chunks"][0]
        if state["evidence_chunks"]
        else f"Based on your last {state['n_readings']} recorded {state['category']} readings (zone: {state['zone']})"
    )
    state["trace"].append("recommendation_node: generated recommendation text")
    return state


def _build_graph():
    graph = StateGraph(RecommendationState)
    graph.add_node("retrieve_knowledge", knowledge_node)
    graph.add_node("predict_usage_node", prediction_node)
    graph.add_node("generate_recommendation", recommendation_node)

    graph.set_entry_point("retrieve_knowledge")
    graph.add_edge("retrieve_knowledge", "predict_usage_node")
    graph.add_edge("predict_usage_node", "generate_recommendation")
    graph.add_edge("generate_recommendation", END)

    return graph.compile()


_compiled_graph = _build_graph()


def run_recommendation_graph(
    db: Session,
    household_id: int,
    category: str,
    unit: str,
    zone: str,
    readings: list[float],
) -> RecommendationState:
    """Entry point recommendation_service.py calls instead of invoking the
    three agents directly. Returns the final state, including `trace` —
    useful for debugging/demoing which node produced what (the
    "explainable AI" claim, made literally inspectable)."""
    initial_state: RecommendationState = {
        "db": db,
        "household_id": household_id,
        "category": category,
        "unit": unit,
        "zone": zone,
        "readings": readings,
        "n_readings": len(readings),
        "evidence_chunks": [],
        "prediction": 0.0,
        "confidence": 0.0,
        "recommendation_text": "",
        "evidence_source": "",
        "trace": [],
    }
    return _compiled_graph.invoke(initial_state)
