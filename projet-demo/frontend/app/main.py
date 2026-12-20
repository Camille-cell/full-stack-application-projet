# app/main.py
from urllib.parse import urlencode
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from app.api_client import ApiError, api_client
from app.routers import items, reservations, auth
from app.templating import BASE_DIR, templates
from app.auth import COOKIE_JETON, csrf_token_for


app = FastAPI(title="GearShare — frontend")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(items.router)
app.include_router(reservations.router)
app.include_router(auth.router)

@app.get("/", include_in_schema=False)
def home(request: Request) -> Response:
    token = request.cookies.get(COOKIE_JETON)
    if not token:
        return RedirectResponse(url="/items", status_code=307)

    dashboard = api_client.get_dashboard(token)
    reminders = api_client.list_reservation_reminders(token)
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "dashboard": dashboard,
            "rappels": reminders,
            "csrf_token": csrf_token_for(token),
        },
    )


@app.exception_handler(ApiError)
def api_error_page(request: Request, exc: ApiError) -> Response:
    if exc.status_code == 401:
        cible = "/connexion"
        if request.method == "GET":
            cible += "?" + urlencode({"suivant": request.url.path})
        response = RedirectResponse(cible, status_code=303)
        response.delete_cookie(COOKIE_JETON)
        return response

    return templates.TemplateResponse(
        request,
        "erreur.html",
        {"message": " ".join(exc.messages())},
        status_code=exc.status_code,
    )