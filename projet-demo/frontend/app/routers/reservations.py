from datetime import date

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.templating import templates

router = APIRouter()


@router.post(
    "/items/{item_id}/reservations",
    response_class=HTMLResponse,
)
def create_reservation_page(
    request: Request,
    item_id: int,
    date_debut: date = Form(...),
    date_fin: date = Form(...),
) -> Response:
    saisie = {
        "date_debut": date_debut.isoformat(),
        "date_fin": date_fin.isoformat(),
    }

    try:
        api_client.create_reservation(
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        )

    except ApiError as exc:
        #  l'erreur de validation 422 et 409 sont traitées ici.
        if exc.status_code not in (422, 409):
            raise

        item = api_client.get_item(item_id)
        reservations = api_client.list_reservations(item_id=item_id)

        if exc.status_code==409:
            erreurs=[exc.messages()]
            status_code=409
        else :
            erreurs=exc.messages()
            status_code=422
            
        return templates.TemplateResponse(
            request,
            "items/detail.html",
            {
                "item": item,
                "reservations": reservations,
                "erreurs": exc.messages(),
                "saisie": saisie,
            },
            status_code=status_code,
        )

    # Succès : redirection après le POST.
    return RedirectResponse(
        url=f"/items/{item_id}?reservation=ok",
        status_code=303,
    )


@router.post("/reservations/{reservation_id}")
def cancel_reservation_page(
    reservation_id: int,
    item_id: int = Form(...),
    statut: str = Form(...),
) -> RedirectResponse:
    # Le client API envoie le PATCH avec le statut "annulee".
    # Le champ statut reçu fait partie du formulaire HTML.
    try:
        api_client.cancel_reservation(reservation_id)

    except ApiError as exc:
        if exc.status_code != 409:
            raise

        # La page de détail affichera un message spécifique.
        return RedirectResponse(
            url=f"/items/{item_id}?annulation=deja_annulee",
            status_code=303,
        )

    return RedirectResponse(
        url=f"/items/{item_id}",
        status_code=303,
    )