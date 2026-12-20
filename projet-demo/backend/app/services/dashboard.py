from sqlalchemy.orm import Session

from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.schemas.dashboard import DashboardItemRead, DashboardRead


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.item_repository = ItemRepository(db)
        self.reservation_repository = ReservationRepository(db)

    def get_dashboard(self, user_id: int) -> DashboardRead:
        borrower_counts = (
            self.reservation_repository.count_statuses_for_borrower(user_id)
        )
        owner_counts = self.reservation_repository.count_statuses_for_owner(user_id)
        item_count = self.item_repository.count_for_owner(user_id)
        items = self.item_repository.list_for_owner(
            owner_id=user_id,
            skip=0,
            limit=item_count,
        )

        return DashboardRead(
            emprunts_actifs=borrower_counts["active"],
            emprunts_termines=borrower_counts["terminee"],
            prets_actifs=owner_counts["active"],
            prets_termines=owner_counts["terminee"],
            objets_possedes=item_count,
            objets=[DashboardItemRead.model_validate(item) for item in items],
        )
