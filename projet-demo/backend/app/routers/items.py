# app/routers/items.py

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item import ItemService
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


@router.get("/{item_id}", response_model=ItemRead)
def get_item(
    item_id: int = Path(ge=1),
    db: DbSession = None,
):
    return ItemService(db).get(item_id)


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
    item = service.get(item_id)
    # PUT remplace les champs modifiables de l'objet.
    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Vous n'êtes pas propriétaire de cet item.",
        )
    return service.update(item_id, payload.model_dump())


@router.patch("/{item_id}", response_model=ItemRead)
def patch_item(
    item_id: int,
    payload: ItemUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    service = ItemService(db)
    item = service.get(item_id)

    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Vous n'êtes pas propriétaire de cet item.",
        )

    return service.update(
        item_id,
        payload.model_dump(exclude_unset=True),
    )


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    
)
def delete_item(item_id: int, db: DbSession, current_user: CurrentUser,):
    service=ItemService(db)
    item = service.get(item_id)

    if item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Vous n'êtes pas propriétaire de cet item.",
        )
    service.delete(item_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
