"""create avis

Revision ID: a6c841f3092d
Revises: 9bf83c1e12ad
Create Date: 2026-12-19 09:17:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a6c841f3092d"
down_revision: Union[str, Sequence[str], None] = "9bf83c1e12ad"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "avis",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("reservation_id", sa.BigInteger(), nullable=True),
        sa.Column("emprunteur_id", sa.BigInteger(), nullable=True),
        sa.Column("preteur_id", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.Integer(), nullable=False),
        sa.Column("commentaire", sa.Text(), nullable=True),
        sa.Column(
            "emprunteur_display_name_snapshot",
            sa.String(length=80),
            nullable=False,
        ),
        sa.CheckConstraint(
            "note BETWEEN 1 AND 5",
            name="ck_avis_note_between_1_and_5",
        ),
        sa.ForeignKeyConstraint(
            ["emprunteur_id"],
            ["users.id"],
            name="fk_avis_emprunteur_id",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["preteur_id"],
            ["users.id"],
            name="fk_avis_preteur_id",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["reservation_id"],
            ["reservations.id"],
            name="fk_avis_reservation_id",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reservation_id", name="uq_avis_reservation_id"),
    )
    op.create_index("ix_avis_preteur_id", "avis", ["preteur_id"])


def downgrade() -> None:
    op.drop_index("ix_avis_preteur_id", table_name="avis")
    op.drop_table("avis")
