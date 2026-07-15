"""
Recommendation Agent (Phase 1) — replaces the templated strings in
app/services/recommendation_service.py with an LLM-generated, explainable
recommendation, while keeping the same fields the frontend already renders
(recommendation_text, confidence_score, evidence_source).

Works with either OpenAI or Azure OpenAI — set OPENAI_API_KEY (and
AZURE_OPENAI_ENDPOINT / OPENAI_API_VERSION if using Azure) in backend/.env.

If no key is configured, or the call fails for any reason, this falls back
to the same rule-based template the Day 1-2 stub used — so the demo never
breaks because of a flaky API key or rate limit during judging.
"""
import os

try:
    from openai import OpenAI, AzureOpenAI
except ImportError:  # openai package not installed yet
    OpenAI = None
    AzureOpenAI = None


def _get_client():
    if OpenAI is None:
        return None
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    if azure_endpoint:
        return AzureOpenAI(
            azure_endpoint=azure_endpoint,
            api_key=api_key,
            api_version=os.getenv("OPENAI_API_VERSION", "2024-08-01-preview"),
        )
    return OpenAI(api_key=api_key)


def _fallback_text(category: str, unit: str, prediction: float, n: int, zone: str, evidence: list[str] | None = None) -> str:
    base = (
        f"Your predicted {category} use for tomorrow is {prediction} {unit}. "
        f"Consider shifting non-essential {category} use to off-peak hours to "
        f"reduce cost and strain on the grid."
    )
    if evidence:
        base += f" ({evidence[0]})"
    return base


def generate_recommendation_text(
    category: str,
    unit: str,
    prediction: float,
    confidence: float,
    n_readings: int,
    zone: str,
    evidence_chunks: list[str] | None = None,
) -> str:
    client = _get_client()
    if client is None:
        return _fallback_text(category, unit, prediction, n_readings, zone, evidence_chunks)

    model = os.getenv("OPENAI_MODEL", "gpt-5.5")

    evidence_block = ""
    if evidence_chunks:
        joined = " ".join(evidence_chunks[:3])
        evidence_block = f" Relevant local context (cite naturally if useful): {joined}"

    prompt = (
        f"You are a sustainability assistant for a South African household in "
        f"zone '{zone}'. Their predicted {category} usage for tomorrow is "
        f"{prediction} {unit}, based on {n_readings} recent readings "
        f"(model confidence: {confidence}).{evidence_block} Write ONE short "
        f"(max 2 sentence), specific, actionable, encouraging recommendation to "
        f"reduce {category} use or cost. Do not mention the confidence score "
        f"in the text itself."
    )

    try:
        response = client.chat.completions.create(
            model=model,
            max_tokens=120,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.choices[0].message.content.strip()
        return text if text else _fallback_text(category, unit, prediction, n_readings, zone, evidence_chunks)
    except Exception:
        # Any API/network/auth failure — degrade gracefully rather than 500
        return _fallback_text(category, unit, prediction, n_readings, zone, evidence_chunks)
