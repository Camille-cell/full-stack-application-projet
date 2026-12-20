# app/routers/items.py

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status, HTTPException
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse

from app.db.session import get_db
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.schemas.reservation import ReservationRead
from app.services.item import ItemService
from app.services.reservation import ReservationService
from app.api.deps import CurrentUser

router = APIRouter(prefix="/items", tags=["items"])

DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=list[ItemRead])
def list_items(
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    q: str | None = None,
    disponible: bool | None = None,
):
    service = ItemService(db)

    return service.list(
        skip=skip,
        limit=limit,
        search=q,
        disponible=disponible,
    )


@router.get("/mes", response_model=list[ItemRead])
def list_my_items(
    current_user: CurrentUser,
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return ItemService(db).list_for_owner(
        owner_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get("/{item_id}", response_model=ItemRead)
def get_item(
    item_id: int = Path(ge=1),
    db: DbSession = None,
):
    return ItemService(db).get(item_id)


@router.get(
    "/{item_id}/reservations/actives",
    response_model=list[ReservationRead],
)
def list_active_item_reservations(
    current_user: CurrentUser,
    db: DbSession,
    item_id: int = Path(ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return ReservationService(db).list_active_for_item(
        item_id=item_id,
        owner_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
)
def create_item(payload: ItemCreate, db: DbSession, current_user:CurrentUser,):
    # L'ownership sera traité ultérieurement.
    item = Item( **payload.model_dump(),
    owner_id=current_user.id,)

    return ItemService(db).create(item)


@router.put("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: int,
    payload: ItemCreate,
    db: DbSession,
    current_user: CurrentUser,
):
    service = ItemService(db)
    
    return service.update(item_id, payload.model_dump(), user_id=current_user.id,)


@router.patch("/{item_id}", response_model=ItemRead)
def patch_item(
    item_id: int,
    payload: ItemUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    service = ItemService(db)

    return service.update(
        item_id,
        payload.model_dump(exclude_unset=True),
        user_id=current_user.id
    )


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    
)
def delete_item(item_id: int, db: DbSession, current_user: CurrentUser,):
    service=ItemService(db)
    
    service.delete(item_id, user_id=current_user.id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
