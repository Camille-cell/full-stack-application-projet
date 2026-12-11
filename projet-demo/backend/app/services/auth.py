from sqlalchemy.orm import Session
from app.core.exceptions import EmailDejaUtilisee
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate

class AuthService:
    
    def __init__(self, db : Session) -> None : 
        self.repository=UserRepository(db)

    def register(self, data : UserCreate) -> User:

        existing_user=self.repository.get_by_email(str(data.email))

        if existing_user is not None : 
            raise EmailDejaUtilisee( "Cette adresse email est déjà utilisée.")
        
        password_hash=hash_password(data.password)

        user=User(email=str(data.email),
                  password_hash=password_hash,
                  display_name=data.display_name)
        
        return self.repository.add(user)

    def authenticate_user(self, email : str, password : str) -> User | None : 
        user=self.repository.get_by_email(email)
        if user is None : 
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user