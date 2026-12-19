from typing import Annotated

from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.session import get_db
from app.schemas.avis import AvisCreate, AvisRead, ReputationRead
from app.services.avis import AvisService


router = APIRouter(tags=["avis"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/reservations/{reservation_id}/avis",
    response_model=AvisRead,
    status_code=status.HTTP_201_CREATED,
)
def create_avis(
    payload: AvisCreate,
    current_user: CurrentUser,
    db: DbSession,
    reservation_id: int = Path(ge=1),
) -> AvisRead:
    avis = AvisService(db).create(
        reservation_id=reservation_id,
        emprunteur=current_user,
        note=payload.note,
        commentaire=payload.commentaire,
    )
    return AvisRead.model_validate(avis)


@router.get(
    "/users/{preteur_id}/avis",
    response_model=ReputationRead,
)
def get_reputation(
    _current_user: CurrentUser,
    db: DbSession,
    preteur_id: int = Path(ge=1),
) -> ReputationRead:
    avis, nombre_avis, moyenne = AvisService(db).get_reputation(preteur_id)
    return ReputationRead(
        preteur_id=preteur_id,
        avis=avis,
        nombre_avis=nombre_avis,
        moyenne=moyenne,
    )
