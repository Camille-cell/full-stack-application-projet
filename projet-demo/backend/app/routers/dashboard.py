from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.session import get_db
from app.schemas.dashboard import DashboardRead
from app.services.dashboard import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=DashboardRead)
def get_dashboard(
    current_user: CurrentUser,
    db: DbSession,
) -> DashboardRead:
    return DashboardService(db).get_dashboard(user_id=current_user.id)
