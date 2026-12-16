# app/api/deps.py
from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.user import UserRepository



def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    auto_error=False,
)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentification invalide.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Vérifier la présence du jeton
    if token is None:
        raise credentials_exception

    # Décoder le jeton avec la decode_access_token()
    try:
        user_id = decode_access_token(token)
    except Exception:
        raise credentials_exception

    # Rechercher l'utilisateur en base
    repository = UserRepository(db)
    user = repository.get_by_id(user_id)

    if user is None:
        raise credentials_exception

    return user


# Alias réutilisable dans les routes
CurrentUser = Annotated[User, Depends(get_current_user)]
