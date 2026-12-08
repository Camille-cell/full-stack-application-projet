from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserRead
from app.services.auth import AuthService

router=APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register",response_model=UserRead, status_code=status.HTTP_201_CREATED,)

def register(
    data : UserCreate,
    db : Session = Depends(get_db),
) -> UserRead : 
    service = AuthService(db)
    user= service.register(data)

    return UserRead.model_validate(user)