
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.item import Item
from app.repositories.item import ItemRepository
from app.core.exceptions import RessourceIntrouvable, AccesRefuse


class ItemService:
    def __init__(self, db: Session) -> None:
        self.repository = ItemRepository(db)

    def _check_owner(self, item, user_id : int):
            if item.owner_id!=user_id:
                raise AccesRefuse("Vous n'êtes pas propriétaire de cet item.")

    def get(self, item_id: int) -> Item:
        item = self.repository.get_by_id(item_id)

        if item is None:
            raise RessourceIntrouvable(
                f"L'objet {item_id} est introuvable."
            )

        return item

    def list(
        self,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        disponible: bool | None = None,
    ) -> list[Item]:
        normalized_search = search.strip() if search is not None else None
        if normalized_search == "":
            normalized_search = None

        return self.repository.list(
            skip=skip,
            limit=limit,
            search=normalized_search,
            disponible=disponible,
        )

    def list_for_owner(
        self,
        owner_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Item]:
        return self.repository.list_for_owner(
            owner_id=owner_id,
            skip=skip,
            limit=limit,
        )

    def create(self, item: Item) -> Item:
        return self.repository.add(item)

    def update(self, item_id: int, data: dict, user_id : int, ) -> Item:

        item = self.get(item_id)

        self._check_owner(item, user_id)

        for field, value in data.items():
            setattr(item, field, value)

        return item

    def delete(self, item_id: int, user_id : int, ) -> None:

        item = self.get(item_id)
        self._check_owner(item, user_id)
        self.repository.delete(item)

    