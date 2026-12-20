
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import CurrentUser
from app.schemas.reservation import (
    ReservationBorrowerRead,
    ReservationCreate,
    ReservationRead,
    ReservationReminderRead,
    ReservationUpdate,
)
from app.services.reservation import ReservationService
from app.core.exceptions import (
    RessourceIntrouvable,
    ConflitReservation,
    AccesRefuse
)

router = APIRouter(prefix="/reservations", tags=["reservations"])


def get_service_error(exc):
    if isinstance(exc, RessourceIntrouvable):
        raise HTTPException(status_code=404, detail=exc.message)

    if isinstance(exc, ConflitReservation):
        raise HTTPException(status_code=409, detail=exc.message)

    if isinstance(exc, AccesRefuse):
        raise HTTPException(status_code=403, detail=exc.message)

    raise exc


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(
    payload: ReservationCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    service = ReservationService(db)

    try:
        return service.create(
            item_id=payload.item_id,
            borrower_id=current_user.id,
            date_debut=payload.date_debut,
            date_fin=payload.date_fin,
        )
    except (RessourceIntrouvable, ConflitReservation) as exc:
        get_service_error(exc)


@router.get("", response_model=list[ReservationBorrowerRead])
def list_reservations(
    current_user: CurrentUser,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    reservations = ReservationService(db).list_for_borrower_with_avis_status(
        borrower_id=current_user.id,
        item_id=item_id,
        skip=skip,
        limit=limit,
    )
    return [
        ReservationBorrowerRead(
            **ReservationRead.model_validate(reservation).model_dump(),
            avis_depose=avis_depose,
        )
        for reservation, avis_depose in reservations
    ]


@router.get("/rappels", response_model=list[ReservationReminderRead])
def list_reservation_reminders(
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    reminders = ReservationService(db).list_reminders(user_id=current_user.id)
    return [
        ReservationReminderRead(
            id=reminder.reservation.id,
            item_id=reminder.reservation.item_id,
            item_titre=reminder.reservation.item.titre,
            date_debut=reminder.reservation.date_debut,
            date_fin=reminder.reservation.date_fin,
            jours_avant_debut=reminder.jours_avant_debut,
            jours_avant_fin=reminder.jours_avant_fin,
            a_cloturer=reminder.a_cloturer,
            peut_cloturer=reminder.peut_cloturer,
            emprunteur_nom_affiche=(
                reminder.reservation.borrower.display_name
                if reminder.reservation.item.owner_id == current_user.id
                else None
            ),
        )
        for reminder in reminders
    ]


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(
    reservation_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    try:
        return ReservationService(db).get(reservation_id=reservation_id, borrower_id=current_user.id)
    except RessourceIntrouvable as exc:
        get_service_error(exc)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def cancel_reservation(
    reservation_id: int,
    payload: ReservationUpdate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    try:
        return ReservationService(db).cancel(reservation_id, user_id=current_user.id)
    except (RessourceIntrouvable, ConflitReservation) as exc:
        get_service_error(exc)


@router.post("/{reservation_id}/cloturer", response_model=ReservationRead)
def close_reservation(
    reservation_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    try:
        return ReservationService(db).close(
            reservation_id=reservation_id,
            user_id=current_user.id,
        )
    except (RessourceIntrouvable, ConflitReservation, AccesRefuse) as exc:
        get_service_error(exc)
