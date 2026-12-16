from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserRead
from app.services.auth import AuthService

from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import create_access_token
from app.core.config import settings
from app.schemas.user import TokenResponse
from app.api.deps import CurrentUser

router=APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register",response_model=UserRead, status_code=status.HTTP_201_CREATED,)

def register(
    data : UserCreate,
    db : Session = Depends(get_db),
) -> UserRead : 
    service = AuthService(db)
    user= service.register(data)

    return UserRead.model_validate(user)

@router.post("/login", response_model=TokenResponse)
def login(form_data:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db))-> TokenResponse : 

    service=AuthService(db)
    user=service.authenticate_user(email=form_data.username, password=form_data.password)

    if user is None : 
        raise HTTPException(
        status_code=401,
        detail="Email ou mmot de passe incorrect.",
        headers={"WWW-Authenticate": "Bearer"}
    )
    access_token=create_access_token(user.id)
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.jwt_expire_minutes*60
    )


@router.get("/me", response_model=UserRead)
def get_me(current_user: CurrentUser) -> UserRead:
    return UserRead.model_validate(current_user)
