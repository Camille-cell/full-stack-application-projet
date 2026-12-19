from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.avis import Avis


class AvisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_reservation_id(self, reservation_id: int) -> Avis | None:
        stmt = select(Avis).where(Avis.reservation_id == reservation_id)
        return self.db.scalar(stmt)

    def list_by_preteur(self, preteur_id: int) -> list[Avis]:
        stmt = (
            select(Avis)
            .where(Avis.preteur_id == preteur_id)
            .order_by(Avis.id)
        )
        return list(self.db.scalars(stmt).all())

    def reservation_ids_with_avis(
        self,
        reservation_ids: Sequence[int],
    ) -> set[int]:
        if not reservation_ids:
            return set()

        stmt = select(Avis.reservation_id).where(
            Avis.reservation_id.in_(reservation_ids)
        )
        return {
            reservation_id
            for reservation_id in self.db.scalars(stmt).all()
            if reservation_id is not None
        }

    def add(self, avis: Avis) -> Avis:
        self.db.add(avis)
        self.db.flush()
        return avis
