"""add_preteur_display_name_snapshot

Revision ID: 58305ee86528
Revises: a6c841f3092d
Create Date: 2026-12-19 09:59:23.537236

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '58305ee86528'
down_revision: Union[str, Sequence[str], None] = 'a6c841f3092d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "avis",
        sa.Column(
            "preteur_display_name_snapshot",
            sa.String(length=80),
            nullable=True,
        ),
    )

    # Récupérer le nom du prêteur pour les avis déjà enregistrés.
    op.execute("""
        UPDATE avis
        SET preteur_display_name_snapshot = COALESCE(
            (
                SELECT users.display_name
                FROM users
                WHERE users.id = avis.preteur_id
            ),
            'Utilisateur supprimé'
        )
    """)

    op.alter_column(
        "avis",
        "preteur_display_name_snapshot",
        existing_type=sa.String(length=80),
        nullable=False,
    )


def downgrade() -> None:
    op.drop_column("avis", "preteur_display_name_snapshot")