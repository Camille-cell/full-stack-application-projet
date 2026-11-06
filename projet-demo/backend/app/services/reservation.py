
from datetime import date

from sqlalchemy.orm import Session

from app.models.reservation import Reservation
from app.repositories.reservation import ReservationRepository
from app.services.item import ItemService
from app.core.exceptions import (
    RessourceIntrouvable,
    ConflitReservation,
)


class ReservationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ReservationRepository(db)
        self.item_service = ItemService(db)

    def get(self, reservation_id: int) -> Reservation:
        reservation = self.repository.get_by_id(reservation_id)

        if reservation is None:
            raise RessourceIntrouvable(
                f"La réservation {reservation_id} est introuvable."
            )

        return reservation

    def list(
        self,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        return self.repository.list(
            item_id=item_id,
            skip=skip,
            limit=limit,
        )

    def create(
        self,
        item_id: int,
        borrower_id: int,
        date_debut: date,
        date_fin: date,
    ) -> Reservation:
        # Vérifier que l'objet existe
        item = self.item_service.get(item_id)

        # Vérifier que l'objet est disponible
        if not item.disponible:
            raise ConflitReservation(
                f"L'objet {item_id} n'est pas disponible."
            )

        # Vérifier l'absence de chevauchement
        if self.repository.has_active_overlap(
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        ):
            raise ConflitReservation(
                "Une réservation active existe déjà sur cette période."
            )

        reservation = Reservation(
            item_id=item_id,
            borrower_id=borrower_id,
            date_debut=date_debut,
            date_fin=date_fin,
            statut="active",
        )
        print("AVANT INSERTION :", reservation.__dict__)

        result = self.repository.add(reservation)

        print("APRES INSERTION :", result.__dict__)
        print("BORROWER ID :", result.borrower_id)

        return result
        return self.repository.add(reservation)

    def cancel(self, reservation_id: int) -> Reservation:
        reservation = self.get(reservation_id)

        # Seule une réservation active peut être annulée
        if reservation.statut != "active":
            raise ConflitReservation(
                "Seule une réservation active peut être annulée."
            )

        reservation.statut = "annulee"
        return self.repository.update(reservation)

