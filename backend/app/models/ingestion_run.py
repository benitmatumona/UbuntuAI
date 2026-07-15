"""
Phase 5 — tracks every Research Agent refresh attempt (per source), so
ingestion failures are visible in the DB instead of only in server logs
that nobody's watching.
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.db.base import Base


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)        # "eskom" | "nersa" | "openmeteo" | "openaq"
    status = Column(String, nullable=False)          # "ok" | "failed"
    row_count = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    ran_at = Column(DateTime(timezone=True), server_default=func.now())
