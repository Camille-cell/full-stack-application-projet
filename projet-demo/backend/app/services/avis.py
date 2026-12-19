from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AccesRefuse,
    ConflitAvis,
    RessourceIntrouvable,
)
from app.models.avis import Avis
from app.models.user import User
from app.repositories.avis import AvisRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository
from app.services.item import ItemService


class AvisService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = AvisRepository(db)
        self.reservation_repository = ReservationRepository(db)
        self.user_repository = UserRepository(db)
        self.item_service = ItemService(db)

    def create(
        self,
        reservation_id: int,
        emprunteur: User,
        note: int,
        commentaire: str | None,
    ) -> Avis:
        reservation = self.reservation_repository.get_by_id(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable("Réservation introuvable.")

        if reservation.borrower_id != emprunteur.id:
            raise AccesRefuse(
                "Seul l'emprunteur associé peut déposer un avis."
            )

        if reservation.statut != "terminee":
            raise ConflitAvis(
                "Un avis ne peut être déposé qu'après la clôture du prêt."
            )

        if self.repository.get_by_reservation_id(reservation_id) is not None:
            raise ConflitAvis(
                "Un avis existe déjà pour cette réservation."
            )

        item = self.item_service.get(reservation.item_id)
        avis = Avis(
            reservation_id=reservation.id,
            emprunteur_id=emprunteur.id,
            preteur_id=item.owner_id,
            note=note,
            commentaire=commentaire,
            emprunteur_display_name_snapshot=emprunteur.display_name,
            preteur_display_name_snapshot=item.owner.display_name,
        )

        try:
            return self.repository.add(avis)
        except IntegrityError as exc:
            diagnostic = getattr(exc.orig, "diag", None)
            if (
                getattr(diagnostic, "constraint_name", None)
                == "uq_avis_reservation_id"
            ):
                raise ConflitAvis(
                    "Un avis existe déjà pour cette réservation."
                ) from exc
            raise

    def get_reputation(
        self,
        preteur_id: int,
    ) -> tuple[list[Avis], int, Decimal | None]:
        if self.user_repository.get_by_id(preteur_id) is None:
            raise RessourceIntrouvable(
                f"Le prêteur {preteur_id} est introuvable."
            )

        avis = self.repository.list_by_preteur(preteur_id)
        nombre_avis = len(avis)
        if not nombre_avis:
            return avis, 0, None

        moyenne = (
            Decimal(sum(entry.note for entry in avis)) / nombre_avis
        ).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return avis, nombre_avis, moyenne
