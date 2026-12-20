from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import auth, avis, dashboard, items, reservations
from app.models import Item, User, Reservation
from app.core.exceptions import (
    DomainError,
    RessourceIntrouvable,
    ConflitReservation,
    ConflitAvis,
    AccesRefuse,
    EmailDejaUtilisee,
)

app = FastAPI(title="GearShare API", version="0.1.0")
app.include_router(items.router)
app.include_router(dashboard.router)
app.include_router(reservations.router)
app.include_router(avis.router)
app.include_router(auth.router)

@app.get("/health", tags=["monitoring"])
def health():
    return {"status": "ok"}

@app.exception_handler(DomainError)
async def handle_domain_error(
    request: Request,
    exc: DomainError,
) -> JSONResponse:
    if isinstance(exc, RessourceIntrouvable):
        status_code = 404
    elif isinstance(exc, (ConflitReservation, ConflitAvis)):
        status_code = 409
    elif isinstance(exc, EmailDejaUtilisee):
        status_code = 409
    elif isinstance(exc, AccesRefuse):
        status_code = 403
    else:
        status_code = 400

    return JSONResponse(
        status_code=status_code,
        content={"detail": exc.message},
    )
