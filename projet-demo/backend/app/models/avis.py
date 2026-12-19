
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Avis(Base):
    __tablename__ = "avis"
    __table_args__ = (
        UniqueConstraint("reservation_id", name="uq_avis_reservation_id"),
        CheckConstraint(
            "note BETWEEN 1 AND 5",
            name="ck_avis_note_between_1_and_5",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    reservation_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "reservations.id",
            ondelete="SET NULL",
            name="fk_avis_reservation_id",
        ),
        nullable=True,
    )

    emprunteur_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
            name="fk_avis_emprunteur_id",
        ),
        nullable=True,
    )

    # Identifiant historique : volontairement sans clé étrangère.
    preteur_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        index=True,
    )

    note: Mapped[int] = mapped_column(Integer, nullable=False)
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    emprunteur_display_name_snapshot: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    preteur_display_name_snapshot: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )
