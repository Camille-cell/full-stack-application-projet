
from datetime import date

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.reservation import Reservation
from app.repositories.avis import AvisRepository
from app.repositories.reservation import ReservationRepository
from app.services.item import ItemService
from app.core.exceptions import (
    RessourceIntrouvable,
    ConflitReservation,
    AccesRefuse,
)


class ReservationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = ReservationRepository(db)
        self.avis_repository = AvisRepository(db)
        self.item_service = ItemService(db)

    def get(self, reservation_id: int, borrower_id: int) -> Reservation:
        reservation = self.repository.get_by_id(reservation_id)

        if reservation is None:
            raise RessourceIntrouvable(
                f"La réservation {reservation_id} est introuvable."
            )

        if reservation.borrower_id != borrower_id:
            raise AccesRefuse("Vous ne pouvez pas consulter cette réservation.")
        return reservation

    def list_for_borrower(
        self,
        borrower_id : int,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        return self.repository.list_for_borrower(
            borrower_id=borrower_id,
            item_id=item_id,
            skip=skip,
            limit=limit,
        )

    def list_for_borrower_with_avis_status(
        self,
        borrower_id: int,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[tuple[Reservation, bool]]:
        reservations = self.repository.list_for_borrower(
            borrower_id=borrower_id,
            item_id=item_id,
            skip=skip,
            limit=limit,
        )
        reservation_ids_with_avis = self.avis_repository.reservation_ids_with_avis(
            [reservation.id for reservation in reservations]
        )
        return [
            (reservation, reservation.id in reservation_ids_with_avis)
            for reservation in reservations
        ]

    def list_active_for_item(
        self,
        item_id: int,
        owner_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        item = self.item_service.get(item_id)
        if item.owner_id != owner_id:
            raise AccesRefuse(
                "Vous ne pouvez pas consulter les réservations de cet objet."
            )

        return self.repository.list_active_for_item(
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

        # Empêcher de réserver son propre objet
        if item.owner_id == borrower_id:
            raise AccesRefuse(
                "Vous ne pouvez pas réserver votre propre objet."
            )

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
        

        result = self.repository.add(reservation)

        return result
        

    def cancel(self, reservation_id: int, user_id: int) -> Reservation:
        
        reservation = self.repository.get_by_id(reservation_id)

        if reservation is None:
            raise RessourceIntrouvable("Réservation introuvable.")

        item = self.item_service.get(reservation.item_id)

        if (
            reservation.borrower_id != user_id
            and item.owner_id != user_id
        ):
            raise AccesRefuse(
                "Vous ne pouvez pas annuler cette réservation."
            )
        
        if reservation.statut != "active":
            raise ConflitReservation(
                "Seule une réservation active peut être annulée."
            )

        reservation.statut = "annulee"

        return self.repository.update(reservation)

    def close(self, reservation_id: int, user_id: int) -> Reservation:
        reservation = self.repository.get_by_id(reservation_id)

        if reservation is None:
            raise RessourceIntrouvable("Réservation introuvable.")

        item = self.item_service.get(reservation.item_id)
        if item.owner_id != user_id:
            raise AccesRefuse(
                "Vous ne pouvez pas clôturer cette réservation."
            )

        if reservation.statut != "active":
            raise ConflitReservation(
                "Seule une réservation active peut être clôturée."
            )

        reservation.statut = "terminee"
        reservation.terminee_at = func.now()

        return self.repository.update(reservation)

