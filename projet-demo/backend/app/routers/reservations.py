from typing import Any

from fastapi import APIRouter, HTTPException, Query, Body

from app.schemas.reservation import ReservationCreate, ReservationRead


router = APIRouter(prefix="/reservations", tags=["reservations"])

FAKE_DB: dict[int, dict[str, Any]] = {}


def _next_id() -> int:
    return max(FAKE_DB, default=0) + 1


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    item_id: int | None = Query(default=None, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
):
    reservations = list(FAKE_DB.values())

    if item_id is not None:
        reservations = [
            reservation
            for reservation in reservations
            if reservation["item_id"] == item_id
        ]

    return reservations[:limit]


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate):
    reservation_id = _next_id()

    reservation = {
        "id": reservation_id,
        "item_id": payload.item_id,
        "date_debut": payload.date_debut,
        "date_fin": payload.date_fin,
        "statut": "active",
    }

    FAKE_DB[reservation_id] = reservation
    return reservation


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: int):
    reservation = FAKE_DB.get(reservation_id)

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail=f"Reservation {reservation_id} introuvable",
        )

    return reservation

def _annuler_reservation(reservation_id: int):
    """Logique commune d'annulation, utilisée par les deux routes."""
    reservation = FAKE_DB.get(reservation_id)

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail=f"Reservation {reservation_id} introuvable",
        )

    if reservation["statut"] == "annulee":
        raise HTTPException(
            status_code=409,
            detail=f"Reservation {reservation_id} déjà annulée",
        )

    reservation["statut"] = "annulee"
    return reservation


# Ancienne route : conservée pour les tests existants.
@router.post("/{reservation_id}/annuler", response_model=ReservationRead)
def cancel_reservation_legacy(reservation_id: int):
    return _annuler_reservation(reservation_id)


# Nouvelle route : utilisée par le frontend.
@router.patch("/{reservation_id}", response_model=ReservationRead)
def cancel_reservation(
    reservation_id: int,
    statut: str = Body(..., embed=True),
):
    if statut != "annulee":
        raise HTTPException(
            status_code=422,
            detail="Le statut doit être 'annulee'",
        )

    return _annuler_reservation(reservation_id)