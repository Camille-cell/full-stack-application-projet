# app/routers/items.py
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from typing import Annotated
from datetime import date

from app.api_client import ApiError
from app.api_client import api_client
from app.templating import templates
from app.auth import Token

from app.auth import COOKIE_JETON

MESSAGES_RESERVATION = {
    409: "Ce créneau n'est pas disponible.",
    422: "Les dates saisies ne sont pas valides.",
}


router = APIRouter()

def valeurs_vides() -> dict:
    return {
        "titre": "",
        "description": "",
        "tarif_jour": "",
        "disponible": False,
    }

@router.get("/items", response_class=HTMLResponse)
def list_items_page(request: Request) -> HTMLResponse:
    items = api_client.list_items()
    return templates.TemplateResponse(request, "items/list.html", {"items": items})

@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "items/form.html",
        {
            "erreurs": [],
            "saisie": valeurs_vides(),
        },
    )



@router.post("/items", response_class=HTMLResponse)
def create_item_page(
    request: Request,
    titre: str = Form(...),
    description: str = Form(""),
    tarif_jour: float = Form(...),
    disponible: bool = Form(False),
) -> Response:
    
    token = request.cookies.get(COOKIE_JETON)

    if not token:
        return RedirectResponse(
            "/connexion?suivant=/items/new",
            status_code=303,
        )
    saisie = {
        "titre": titre,
        "description": description,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }

    # Un champ texte vide doit devenir une absence de description.
    description_api = description.strip() or None

    try:
        item = api_client.create_item(
            token=token,
            titre=titre,
            description=description_api,
            tarif_jour=tarif_jour,
            disponible=disponible,
        )
    except ApiError as exc:
        if exc.status_code == 401:
            return RedirectResponse(
                "/connexion?suivant=/items/new",
                status_code=303,
            )
        if exc.status_code != 422:
            raise


        return templates.TemplateResponse(
            request,
            "items/form.html",
            {
                "erreurs": exc.messages(),
                "saisie": saisie,
            },
            status_code=422,
        )

    # Création réussie : redirige vers la fiche du nouvel objet.
    return RedirectResponse(
        url=f"/items/{item['id']}",
        status_code=303,
    )

@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail_page(request: Request, item_id: int) -> HTMLResponse:

    item = api_client.get_item(item_id)
    token = request.cookies.get(COOKIE_JETON)
    reservations = []
    if token:
        reservations = api_client.list_reservations(
            token=token,
            item_id=item_id,
        )
    return templates.TemplateResponse(request, "items/detail.html", {"item": item, "reservations": reservations, "erreurs": [], "saisie": {}})

@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    token = request.cookies.get(COOKIE_JETON)

    if not token:
        return RedirectResponse(
            f"/connexion?suivant=/items/{item_id}",
            status_code=303,
        )
    try:
        api_client.create_reservation(token, item_id, date_debut, date_fin)
    except ApiError as exc:
        if exc.status_code not in MESSAGES_RESERVATION:
            raise  # 404, 503... : le gestionnaire global s'en charge
        item = api_client.get_item(item_id)
        return templates.TemplateResponse(
            request,
            "items/detail.html",
            {
                "item": item,
                "erreur": MESSAGES_RESERVATION[exc.status_code],
                "saisie": {"date_debut": date_debut, "date_fin": date_fin},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)