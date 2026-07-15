"""add waste_classifications table for the CV Agent

Revision ID: 9c3f7d1a4b2e
Revises: 7a1c4e9b2f3d
Create Date: 2026-07-15 09:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '9c3f7d1a4b2e'
down_revision = '7a1c4e9b2f3d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "waste_classifications",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column("household_id", sa.Integer(), sa.ForeignKey("households.id"), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("image_filename", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("waste_classifications")
