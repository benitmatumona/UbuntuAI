"""add knowledge_chunks table for the Knowledge Agent

Revision ID: 7a1c4e9b2f3d
Revises: 3829b96c971d
Create Date: 2026-07-14 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision = '7a1c4e9b2f3d'
down_revision = '3829b96c971d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Requires the vector extension — already enabled by backend/init/00-extensions.sql
    # on first container boot. If running against an existing DB, run once manually:
    #   CREATE EXTENSION IF NOT EXISTS vector;
    op.create_table(
        "knowledge_chunks",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("chunk_metadata", sa.JSON(), nullable=True),
        sa.Column("embedding", Vector(1536), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    # Approximate-nearest-neighbor index for fast cosine similarity search
    op.execute(
        "CREATE INDEX knowledge_chunks_embedding_idx ON knowledge_chunks "
        "USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )


def downgrade() -> None:
    op.drop_index("knowledge_chunks_embedding_idx", table_name="knowledge_chunks")
    op.drop_table("knowledge_chunks")
