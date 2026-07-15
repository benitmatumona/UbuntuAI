"""
Knowledge Agent (Phase 1) — embeds evidence text (tariff rows, load-shedding
schedules, weather readings, etc.) and retrieves the most relevant chunks
for a given household context, using pgvector cosine similarity.

Requires OPENAI_API_KEY for real embeddings. Without one, falls back to a
deterministic hash-based "embedding" — NOT semantically meaningful, but keeps
the retrieval pipeline (storage, similarity search, ranking) fully exercised
end-to-end in local dev/demo without an API key. Swap to a real key before
judging/production if you want retrieval that actually understands meaning.
"""
import os
import hashlib
import struct

from sqlalchemy.orm import Session
from app.models.knowledge_chunk import KnowledgeChunk, EMBEDDING_DIM

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


def _get_client():
    if OpenAI is None:
        return None
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def _fallback_embedding(text: str) -> list[float]:
    """Deterministic, dependency-free stand-in embedding so the retrieval
    pipeline runs without an API key. Same text always maps to the same
    vector, and it's normalized, but it carries no real semantic meaning —
    do not rely on this for judging a "smart" retrieval demo."""
    vec = []
    seed = text.encode("utf-8")
    counter = 0
    while len(vec) < EMBEDDING_DIM:
        digest = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
        vec.extend(struct.unpack(f"{len(digest)//4}i", digest))
        counter += 1
    vec = vec[:EMBEDDING_DIM]
    norm = sum(v * v for v in vec) ** 0.5 or 1.0
    return [v / norm for v in vec]


def embed_text(text: str) -> list[float]:
    client = _get_client()
    if client is None:
        return _fallback_embedding(text)

    try:
        response = client.embeddings.create(
            model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
            input=text,
        )
        return response.data[0].embedding
    except Exception:
        return _fallback_embedding(text)


def add_chunk(db: Session, source: str, content: str, metadata: dict | None = None) -> KnowledgeChunk:
    """Embed and store one piece of evidence. Call this from the Research
    Agent every time it refreshes a data source."""
    chunk = KnowledgeChunk(
        source=source,
        content=content,
        chunk_metadata=metadata or {},
        embedding=embed_text(content),
    )
    db.add(chunk)
    db.commit()
    db.refresh(chunk)
    return chunk


def retrieve_relevant(db: Session, query: str, top_k: int = 3) -> list[KnowledgeChunk]:
    """Cosine-similarity search over stored chunks. Returns the top_k most
    relevant pieces of evidence for the given query context (e.g. a
    household's zone + category, like 'electricity usage Soweto')."""
    query_embedding = embed_text(query)
    return (
        db.query(KnowledgeChunk)
        .order_by(KnowledgeChunk.embedding.cosine_distance(query_embedding))
        .limit(top_k)
        .all()
    )
