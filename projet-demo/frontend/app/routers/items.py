# app/routers/items.py
from fastapi import APIRouter, Query, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from typing import Annotated, Any
from datetime import date
from urllib.parse import urlencode

from app.api_client import ApiError
from app.api_client import api_client
from app.templating import templates
from app.auth import COOKIE_JETON, csrf_token_for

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


def item_detail_response(
    request: Request,
    item_id: int,
    *,
    erreurs: list[str] | None = None,
    saisie: dict[str, Any] | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    item = api_client.get_item(item_id)
    token = request.cookies.get(COOKIE_JETON)
    current_user = api_client.get_current_user(token) if token else None
    est_proprietaire = bool(
        current_user and current_user["id"] == item["owner"]["id"]
    )

    reservations: list[dict[str, Any]] = []
    reputation = None
    if token and current_user:
        if est_proprietaire:
            reservations = api_client.list_active_item_reservations(
                token=token,
                item_id=item_id,
            )
        else:
            reservations = api_client.list_reservations(
                token=token,
                item_id=item_id,
            )
        reputation = api_client.get_reputation(
            token=token,
            preteur_id=item["owner"]["id"],
        )

    return templates.TemplateResponse(
        request,
        "items/detail.html",
        {
            "item": item,
            "utilisateur_connecte": current_user is not None,
            "est_proprietaire": est_proprietaire,
            "reservations": reservations,
            "reputation": reputation,
            "erreurs": erreurs or [],
            "saisie": saisie or {},
            "csrf_token": csrf_token_for(token) if token else None,
        },
        status_code=status_code,
    )


@router.get("/items", response_class=HTMLResponse)
def list_items_page(
    request: Request,
    q: str | None = None,
    page: int = Query(default=1, ge=1),
) -> HTMLResponse:
    items = api_client.list_items(
        limit=21,
        skip=(page - 1) * 20,
        q=q,
    )
    has_next = len(items) > 20
    displayed_items = items[:20]
    page_out_of_range = page > 1 and not displayed_items

    def page_url(target_page: int) -> str:
        params: dict[str, int | str] = {"page": target_page}
        if q is not None:
            params["q"] = q
        return f"/items?{urlencode(params)}"

    has_previous = page > 1 and not page_out_of_range

    return templates.TemplateResponse(
        request,
        "items/list.html",
        {
            "items": displayed_items,
            "q": q or "",
            "recherche_active": bool(q and q.strip()),
            "page": page,
            "has_previous": has_previous,
            "has_next": has_next,
            "previous_url": page_url(page - 1) if has_previous else None,
            "next_url": page_url(page + 1) if has_next else None,
            "page_out_of_range": page_out_of_range,
            "first_page_url": page_url(1) if page_out_of_range else None,
        },
    )


@router.get(
    "/mes-objets",
    response_class=HTMLResponse,
    response_model=None,
)
def mes_objets_page(
    request: Request,
    page: int = Query(default=1, ge=1),
) -> HTMLResponse | RedirectResponse:
    token = request.cookies.get(COOKIE_JETON)
    if not token:
        return RedirectResponse(
            "/connexion?suivant=/mes-objets",
            status_code=303,
        )

    items = api_client.list_my_items(
        token=token,
        limit=21,
        skip=(page - 1) * 20,
    )
    has_next = len(items) > 20
    displayed_items = items[:20]
    page_out_of_range = page > 1 and not displayed_items

    def page_url(target_page: int) -> str:
        return f"/mes-objets?page={target_page}"

    has_previous = page > 1 and not page_out_of_range

    return templates.TemplateResponse(
        request,
        "items/mes.html",
        {
            "items": displayed_items,
            "page": page,
            "has_previous": has_previous,
            "has_next": has_next,
            "previous_url": page_url(page - 1) if has_previous else None,
            "next_url": page_url(page + 1) if has_next else None,
            "page_out_of_range": page_out_of_range,
            "first_page_url": page_url(1) if page_out_of_range else None,
        },
    )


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
    return item_detail_response(request, item_id)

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
        return item_detail_response(
            request,
            item_id,
            erreurs=exc.messages(),
            saisie={
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)