
from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.item import Item
from app.models.reservation import Reservation


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def get_by_id_for_update(self, reservation_id: int) -> Reservation | None:
        stmt = (
            select(Reservation)
            .where(Reservation.id == reservation_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.db.scalar(stmt)

    def list_for_borrower(
        self,
        borrower_id : int,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        stmt = select(Reservation).where(Reservation.borrower_id==borrower_id)

        # Filtre par objet
        if item_id is not None:
            stmt = stmt.where(Reservation.item_id == item_id)

        # Pagination
        stmt = stmt.order_by(Reservation.id).offset(skip).limit(limit)

        return list(self.db.scalars(stmt).all())

    def list_active_for_item(
        self,
        item_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        stmt = (
            select(Reservation)
            .where(
                Reservation.item_id == item_id,
                Reservation.statut == "active",
            )
            .order_by(Reservation.id)
            .offset(skip)
            .limit(limit)
        )

        return list(self.db.scalars(stmt).all())

    def list_for_reminders(
        self,
        user_id: int,
        latest_start_date: date,
    ) -> list[Reservation]:
        stmt = (
            select(Reservation)
            .join(Reservation.item)
            .where(
                Reservation.statut == "active",
                Reservation.date_debut <= latest_start_date,
                or_(
                    Reservation.borrower_id == user_id,
                    Item.owner_id == user_id,
                ),
            )
            .options(
                joinedload(Reservation.item).joinedload(Item.owner),
                joinedload(Reservation.borrower),
            )
            .order_by(Reservation.id)
        )

        return list(self.db.scalars(stmt).all())

    def has_active_overlap(
        self,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> bool:
        stmt = select(Reservation.id).where(
            Reservation.item_id == item_id,
            Reservation.statut == "active",
            Reservation.date_debut < date_fin,
            Reservation.date_fin > date_debut,
        )

        return self.db.scalar(stmt) is not None

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        return reservation


    def update(self, reservation: Reservation) -> Reservation:
        self.db.flush()
        return reservation
