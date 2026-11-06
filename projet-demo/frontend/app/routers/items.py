# app/routers/items.py
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from typing import Annotated


from app.api_client import ApiError
from app.api_client import api_client
from app.templating import templates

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
            owner_id=1,# TODO séance 5 : utilisateur connecté
            titre=titre,
            description=description_api,
            tarif_jour=tarif_jour,
            disponible=disponible,
        )
    except ApiError as exc:
        # Seule l'erreur de validation du backend est traitée ici.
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
    reservations = api_client.list_reservations(item_id=item_id)
    return templates.TemplateResponse(request, "items/detail.html", {"item": item, "reservations": reservations, "erreurs": [], "saisie": {}})