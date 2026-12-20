"""fix avis historical lender reference

Revision ID: 9e53fc550202
Revises: 58305ee86528
Create Date: 2026-12-19 16:05:35.169684

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9e53fc550202'
down_revision: Union[str, Sequence[str], None] = '58305ee86528'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # La migration « create avis » ne crée plus de clé étrangère sur
    # preteur_id (identifiant historique, volontairement sans FK).
    # On supprime donc la contrainte seulement si elle existe, ce qui
    # reste compatible avec d'anciennes bases où elle avait été créée.
    op.execute("ALTER TABLE avis DROP CONSTRAINT IF EXISTS fk_avis_preteur_id")
    op.alter_column(
        "avis",
        "preteur_id",
        existing_type=sa.BigInteger(),
        nullable=False,
    )

def downgrade() -> None:
    op.alter_column(
        "avis",
        "preteur_id",
        existing_type=sa.BigInteger(),
        nullable=True,
    )

    op.create_foreign_key(
        "fk_avis_preteur_id",
        "avis",
        "users",
        ["preteur_id"],
        ["id"],
        ondelete="SET NULL",
    )