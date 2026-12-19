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

    def add(self, avis: Avis) -> Avis:
        self.db.add(avis)
        self.db.flush()
        return avis
