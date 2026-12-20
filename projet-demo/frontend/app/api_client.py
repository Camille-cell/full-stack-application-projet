# app/api_client.py
import os
from datetime import date
from typing import Any

import httpx


class ApiError(Exception):
    """Erreur renvoyée par le backend, ou backend injoignable."""

    def __init__(self, status_code: int, detail: Any) -> None:
        super().__init__(f"{status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail

    def messages(self) -> list[str]:
        """Renvoie la liste des messages d'erreur à afficher à l'utilisateur."""
        if isinstance(self.detail, str):
            return [self.detail]

        if isinstance(self.detail, list):
            messages = []
            for error in self.detail:
                if isinstance(error, dict):
                    loc = error.get("loc", [])
                    field = str(loc[-1]) if loc else "Champ inconnu"
                    msg = error.get("msg", "Erreur inconnue")
                    messages.append(f"{field} : {msg}")
                else:
                    messages.append(str(error))
            return messages

        return [str(self.detail)]


class ApiClient:
    """Porte d'entrée unique du frontend vers l'API du backend."""

    def __init__(self, base_url: str, timeout: float = 10) -> None:
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def _send(self, method: str, url: str, *, token: str | None = None, **kwargs: Any) -> Any:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = self._http.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None
    
    def login(self, email: str, password: str) -> dict[str, Any]:
        # formulaire OAuth2 : data= (encodé comme un formulaire), pas json=
        return self._send("POST", "/auth/login", data={"username": email, "password": password})

    def register(self, email: str, password: str, display_name: str) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/register",
            json={"email": email, "password": password, "display_name": display_name},
        )


    def list_items(
        self,
        limit: int = 20,
        skip: int = 0,
        q: str | None = None,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            "/items",
            params={"limit": limit, "skip": skip, "q": q},
        )

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_reservation(
        self, token: str, item_id: int, date_debut: date, date_fin: date
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/reservations",
            token=token,
            json={"item_id": item_id, "date_debut": date_debut.isoformat(), "date_fin": date_fin.isoformat()},
        )

    def create_item(
        self,
        *,
        token : str,
        titre: str,
        description: str | None,
        tarif_jour: float,
        disponible: bool,
    ) -> dict[str, Any]:
        """Crée un objet via l'API backend pour l'utilisateur connecté."""
        payload = {

            "titre": titre,
            "description": description,
            "tarif_jour": tarif_jour,
            "disponible": disponible,
        }

        return self._send("POST", "/items", token=token, json=payload)

    def list_reservations(
        self,
        token : str,
        item_id: int,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            "/reservations",
            token=token,
            params={
                "item_id": item_id,
                "limit": limit,
            },
        )

    def list_reservation_reminders(
        self,
        token: str,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            "/reservations/rappels",
            token=token,
        )

    def get_current_user(self, token: str) -> dict[str, Any]:
        return self._send("GET", "/auth/me", token=token)

    def get_dashboard(self, token: str) -> dict[str, Any]:
        return self._send("GET", "/dashboard", token=token)

    def list_my_items(
        self,
        token: str,
        limit: int = 20,
        skip: int = 0,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            "/items/mes",
            token=token,
            params={"limit": limit, "skip": skip},
        )

    def list_active_item_reservations(
        self,
        token: str,
        item_id: int,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            f"/items/{item_id}/reservations/actives",
            token=token,
            params={"limit": limit},
        )

    def close_reservation(
        self,
        token: str,
        reservation_id: int,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            f"/reservations/{reservation_id}/cloturer",
            token=token,
        )

    def create_avis(
        self,
        token: str,
        reservation_id: int,
        note: int,
        commentaire: str | None,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            f"/reservations/{reservation_id}/avis",
            token=token,
            json={"note": note, "commentaire": commentaire},
        )

    def get_reputation(
        self,
        token: str,
        preteur_id: int,
    ) -> dict[str, Any]:
        return self._send(
            "GET",
            f"/users/{preteur_id}/avis",
            token=token,
        )

    def cancel_reservation(self, token: str, reservation_id: int) -> None:
        self._send(
            "PATCH",
            f"/reservations/{reservation_id}",
            token=token,
            json={"statut": "annulee"},
        )

api_client = ApiClient(base_url=os.environ["API_BASE_URL"])