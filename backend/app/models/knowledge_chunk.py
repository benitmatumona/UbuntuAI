"""
Phase 1 — Knowledge Agent storage. Each row is one piece of evidence (a
tariff line, a load-shedding schedule entry, a weather reading, etc.) with
an embedding vector, so the Recommendation Agent can retrieve the most
relevant real evidence instead of only citing "your last N readings."
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from app.db.base import Base

EMBEDDING_DIM = 1536  # matches OpenAI text-embedding-3-small


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)       # e.g. "eskom", "nersa", "openmeteo"
    content = Column(Text, nullable=False)          # human-readable evidence text
    chunk_metadata = Column(JSON, nullable=True)    # e.g. {"zone": "Soweto", "date": "2026-07-14"}
    embedding = Column(Vector(EMBEDDING_DIM), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
