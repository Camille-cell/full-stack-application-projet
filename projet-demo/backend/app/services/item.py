
from sqlalchemy.orm import Session

from app.models.item import Item
from app.repositories.item import ItemRepository
from app.core.exceptions import RessourceIntrouvable


class ItemService:
    def __init__(self, db: Session) -> None:
        self.repository = ItemRepository(db)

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
        return self.repository.list(
            skip=skip,
            limit=limit,
            search=search,
            disponible=disponible,
        )

    def create(self, item: Item) -> Item:
        return self.repository.add(item)

    def update(self, item_id: int, data: dict) -> Item:
        item = self.get(item_id)

        for field, value in data.items():
            setattr(item, field, value)

        return item

    def delete(self, item_id: int) -> None:
        item = self.get(item_id)
        self.repository.delete(item)
