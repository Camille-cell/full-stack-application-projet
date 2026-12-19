
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.models.item import Item


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def list(
        self,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        disponible: bool | None = None,
    ) -> list[Item]:
        stmt = select(Item).options(selectinload(Item.owner))

        # Recherche littérale, partielle et insensible à la casse dans le titre
        if search:
            escaped_search = (
                search.replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )
            pattern = f"%{escaped_search}%"
            stmt = stmt.where(Item.titre.ilike(pattern, escape="\\"))

        # Filtre de disponibilité
        if disponible is not None:
            stmt = stmt.where(Item.disponible == disponible)

        # Pagination
        stmt = stmt.order_by(Item.id).offset(skip).limit(limit)

        return list(self.db.scalars(stmt).all())

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()
