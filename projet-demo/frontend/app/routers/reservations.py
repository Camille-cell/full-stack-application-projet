from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import COOKIE_JETON
from app.routers.items import item_detail_response


router = APIRouter()


def _connexion_requise(item_id: int) -> RedirectResponse:
    return RedirectResponse(
        f"/connexion?suivant=/items/{item_id}",
        status_code=303,
    )


@router.post("/reservations/{reservation_id}")
def cancel_reservation_page(
    request: Request,
    reservation_id: int,
    item_id: int = Form(...),
) -> Response:
    token = request.cookies.get(COOKIE_JETON)
    if not token:
        return _connexion_requise(item_id)

    try:
        api_client.cancel_reservation(token, reservation_id)
    except ApiError as exc:
        if exc.status_code not in (403, 404, 409):
            raise
        return item_detail_response(
            request,
            item_id,
            erreurs=exc.messages(),
            status_code=exc.status_code,
        )

    return RedirectResponse(
        url=f"/items/{item_id}?annulation=ok",
        status_code=303,
    )


@router.post("/reservations/{reservation_id}/cloturer")
def close_reservation_page(
    request: Request,
    reservation_id: int,
    item_id: int = Form(...),
) -> Response:
    token = request.cookies.get(COOKIE_JETON)
    if not token:
        return _connexion_requise(item_id)

    try:
        api_client.close_reservation(token, reservation_id)
    except ApiError as exc:
        if exc.status_code not in (403, 404, 409):
            raise
        return item_detail_response(
            request,
            item_id,
            erreurs=exc.messages(),
            status_code=exc.status_code,
        )

    return RedirectResponse(
        url=f"/items/{item_id}?cloture=ok",
        status_code=303,
    )


@router.post("/reservations/{reservation_id}/avis")
def create_avis_page(
    request: Request,
    reservation_id: int,
    item_id: int = Form(...),
    note: int = Form(...),
    commentaire: str = Form(""),
) -> Response:
    token = request.cookies.get(COOKIE_JETON)
    if not token:
        return _connexion_requise(item_id)

    try:
        api_client.create_avis(
            token=token,
            reservation_id=reservation_id,
            note=note,
            commentaire=commentaire.strip() or None,
        )
    except ApiError as exc:
        if exc.status_code not in (403, 404, 409, 422):
            raise
        return item_detail_response(
            request,
            item_id,
            erreurs=exc.messages(),
            status_code=exc.status_code,
        )

    return RedirectResponse(
        url=f"/items/{item_id}?avis={reservation_id}",
        status_code=303,
    )
