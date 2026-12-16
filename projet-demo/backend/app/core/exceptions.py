# app/core/exceptions.py
class DomainError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class RessourceIntrouvable(DomainError): ...
class ConflitReservation(DomainError): ...
class AccesRefuse(DomainError): ...
class EmailDejaUtilisee(DomainError): ...
class AccesRefuse(DomainError):
    def __init__(self, message="Vous n'avez pas les droits nécessaires.")-> None:
        super().__init__(message)
        