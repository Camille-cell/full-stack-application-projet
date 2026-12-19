"""add reservation completion timestamp

Revision ID: 9bf83c1e12ad
Revises: 440b850b2aa6
Create Date: 2026-12-19 08:54:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9bf83c1e12ad"
down_revision: Union[str, Sequence[str], None] = "440b850b2aa6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "reservations",
        sa.Column("terminee_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("reservations", "terminee_at")
