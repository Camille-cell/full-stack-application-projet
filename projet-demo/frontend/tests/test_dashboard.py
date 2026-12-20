from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api_client import ApiError
from app.auth import csrf_token_for
from app.main import api_client
from app.routers import reservations as reservations_router


def _dashboard(**overrides: Any) -> dict[str, Any]:
    dashboard: dict[str, Any] = {
        "emprunts_actifs": 0,
        "emprunts_termines": 0,
        "prets_actifs": 0,
        "prets_termines": 0,
        "objets_possedes": 0,
        "objets": [],
    }
    dashboard.update(overrides)
    return dashboard


@pytest.fixture(autouse=True)
def mock_dashboard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        api_client,
        "get_dashboard",
        lambda token: _dashboard(),
    )


def _rappel(**overrides: Any) -> dict[str, Any]:
    rappel: dict[str, Any] = {
        "id": 12,
        "item_id": 34,
        "item_titre": "Vélo de ville",
        "date_debut": "2027-01-10",
        "date_fin": "2027-01-15",
        "jours_avant_debut": None,
        "jours_avant_fin": None,
        "a_cloturer": False,
        "peut_cloturer": False,
        "emprunteur_nom_affiche": None,
    }
    rappel.update(overrides)
    return rappel


def _connecter(client: TestClient) -> None:
    client.cookies.set("access_token", "jeton-de-test")


def test_ac_01_9_accueil_masque_section_sans_rappels(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Tableau de bord" in response.text
    assert "Rappels de réservation" not in response.text


def test_ac_01_6_emprunteur_voit_rappel_echu_sans_action(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders(
        [_rappel(a_cloturer=True, emprunteur_nom_affiche=None)]
    )
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "À clôturer." in response.text
    assert 'action="/dashboard/reservations/12/cloturer"' not in response.text
    assert "Clôturer</button>" not in response.text


def test_ac_01_2_debut_dans_trois_jours_affiche_le_delai(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([_rappel(jours_avant_debut=3)])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Commence dans 3 jours." in response.text


def test_ac_01_4_pret_en_cours_affiche_le_delai_avant_fin(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([_rappel(jours_avant_fin=2)])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Se termine dans 2 jours." in response.text


def test_fin_aujourdhui_ne_propose_pas_de_cloture(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders(
        [_rappel(jours_avant_fin=0, emprunteur_nom_affiche="Bob")]
    )
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Se termine aujourd'hui." in response.text
    assert "Clôturer</button>" not in response.text


def test_ac_02_3_preteur_peut_cloturer_depuis_dashboard(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders(
        [
            _rappel(
                a_cloturer=True,
                peut_cloturer=True,
                emprunteur_nom_affiche="Bob",
            )
        ]
    )
    appels: list[tuple[str, int]] = []

    def close_reservation(token: str, reservation_id: int) -> dict[str, Any]:
        appels.append((token, reservation_id))
        return {}

    monkeypatch.setattr(
        reservations_router.api_client,
        "close_reservation",
        close_reservation,
    )
    _connecter(client)

    dashboard = client.get("/")
    assert 'name="csrf_token"' in dashboard.text
    response = client.post(
        "/dashboard/reservations/12/cloturer",
        data={"csrf_token": csrf_token_for("jeton-de-test")},
        follow_redirects=False,
    )

    assert dashboard.status_code == 200
    assert 'action="/dashboard/reservations/12/cloturer"' in dashboard.text
    assert "Emprunteur : Bob" in dashboard.text
    assert response.status_code == 303
    assert response.headers["location"] == "/?cloture=ok"
    assert appels == [("jeton-de-test", 12)]


@pytest.mark.parametrize(
    "submitted_token",
    [None, "protection-invalide"],
    ids=["absente", "invalide"],
)
def test_dashboard_refuse_cloture_sans_jeton_csrf_valide(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    submitted_token: str | None,
) -> None:
    appels: list[int] = []

    def close_reservation(token: str, reservation_id: int) -> dict[str, Any]:
        appels.append(reservation_id)
        return {}

    monkeypatch.setattr(
        reservations_router.api_client,
        "close_reservation",
        close_reservation,
    )
    _connecter(client)
    data = (
        {"csrf_token": submitted_token}
        if submitted_token is not None
        else None
    )

    response = client.post(
        "/dashboard/reservations/12/cloturer",
        data=data,
    )

    assert response.status_code == 403
    assert appels == []


@pytest.mark.parametrize("status_code", [403, 404, 409])
def test_dashboard_affiche_les_erreurs_de_cloture_backend(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    status_code: int,
) -> None:
    def close_reservation(token: str, reservation_id: int) -> dict[str, Any]:
        raise ApiError(status_code, "Clôture refusée.")

    monkeypatch.setattr(
        reservations_router.api_client,
        "close_reservation",
        close_reservation,
    )
    _connecter(client)

    response = client.post(
        "/dashboard/reservations/12/cloturer",
        data={"csrf_token": csrf_token_for("jeton-de-test")},
    )

    assert response.status_code == status_code
    assert "Clôture refusée." in response.text


def test_ac_02_6_dashboard_ne_revele_pas_reservation_tierce(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([_rappel()])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Vélo de ville" in response.text
    assert "Réservation de Charlie" not in response.text


def test_ac_03_1_accueil_connecte_affiche_dashboard(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([_rappel(jours_avant_debut=0)])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Tableau de bord" in response.text
    assert "Commence aujourd'hui." in response.text


def test_ac_03_2_visiteur_accueilli_sur_catalogue(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    appels = mock_list_reservation_reminders([])
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/items"
    assert appels == []


def test_catalogue_reste_accessible_depuis_dashboard(
    client: TestClient,
    mock_list_items,
) -> None:
    mock_list_items(
        [
            {
                "id": 1,
                "titre": "Vélo public",
                "tarif_jour": 10,
                "disponible": True,
            }
        ]
    )
    _connecter(client)

    response = client.get("/items")

    assert response.status_code == 200
    assert "Vélo public" in response.text


def test_ac_03_1_dashboard_affiche_cinq_cartes_et_graphique(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    mock_list_reservation_reminders,
) -> None:
    monkeypatch.setattr(
        api_client,
        "get_dashboard",
        lambda token: _dashboard(
            emprunts_actifs=2,
            emprunts_termines=3,
            prets_actifs=4,
            prets_termines=5,
            objets_possedes=6,
        ),
    )
    mock_list_reservation_reminders([])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert response.text.count('class="carte-statistique"') == 5
    assert "Emprunts actifs" in response.text
    assert "Emprunts terminés" in response.text
    assert "Prêts actifs" in response.text
    assert "Prêts terminés" in response.text
    assert "Objets possédés" in response.text
    assert '<figure class="graphique-activite"' in response.text
    assert response.text.count("class=\"ligne-barre-activite") == 4
    assert 'style="width: 40.0%"' in response.text
    assert 'style="width: 60.0%"' in response.text
    assert 'style="width: 80.0%"' in response.text
    assert 'style="width: 100.0%"' in response.text


def test_ac_03_2_dashboard_affiche_zero_sans_activite(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert response.text.count('class="valeur-statistique">0</p>') == 5
    assert response.text.count('style="width: 0%"') == 4


def test_ac_02_2_dashboard_affiche_tous_les_objets_avec_liens_et_disponibilite(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    mock_list_reservation_reminders,
) -> None:
    owned_items = [
        {"id": 12, "titre": "Vélo", "disponible": True},
        {"id": 13, "titre": "Perceuse", "disponible": False},
    ]
    monkeypatch.setattr(
        api_client,
        "get_dashboard",
        lambda token: _dashboard(
            objets_possedes=len(owned_items),
            objets=owned_items,
        ),
    )
    mock_list_reservation_reminders([])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Vélo" in response.text
    assert "Perceuse" in response.text
    assert 'href="/items/12"' in response.text
    assert 'href="/items/13"' in response.text
    assert "Disponible" in response.text
    assert "Indisponible" in response.text


def test_ac_02_3_dashboard_affiche_zero_et_message_sans_objet(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders([])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Objets possédés" in response.text
    assert "Vous ne possédez aucun objet pour le moment." in response.text
    assert 'href="/mes-objets"' in response.text


def test_ac_03_3_dashboard_ordonne_statistiques_objets_rappels(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    mock_list_reservation_reminders,
) -> None:
    monkeypatch.setattr(
        api_client,
        "get_dashboard",
        lambda token: _dashboard(
            objets_possedes=1,
            objets=[{"id": 12, "titre": "Vélo", "disponible": True}],
        ),
    )
    mock_list_reservation_reminders([_rappel()])
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    positions = [
        response.text.index('id="statistiques-title"'),
        response.text.index('id="objets-title"'),
        response.text.index('id="rappels-title"'),
    ]
    assert positions == sorted(positions)


def test_ac_03_4_rappels_existants_et_action_conserves(
    client: TestClient,
    mock_list_reservation_reminders,
) -> None:
    mock_list_reservation_reminders(
        [
            _rappel(
                a_cloturer=True,
                peut_cloturer=True,
                emprunteur_nom_affiche="Bob",
            )
        ]
    )
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 200
    assert "Rappels de réservation" in response.text
    assert "À clôturer." in response.text
    assert "Emprunteur : Bob" in response.text
    assert 'action="/dashboard/reservations/12/cloturer"' in response.text


def test_ac_05_1_erreur_api_ne_devient_pas_des_statistiques_a_zero(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_dashboard(token: str) -> dict[str, Any]:
        raise ApiError(503, "API indisponible.")

    monkeypatch.setattr(api_client, "get_dashboard", fail_dashboard)
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 503
    assert "API indisponible." in response.text
    assert "carte-statistique" not in response.text
    assert "Vous ne possédez aucun objet pour le moment." not in response.text


def test_ac_05_1_erreur_api_objets_personnels_ne_devient_pas_liste_vide(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_my_items(
        token: str,
        limit: int,
        skip: int,
    ) -> list[dict[str, Any]]:
        raise ApiError(503, "Objets indisponibles.")

    monkeypatch.setattr(api_client, "list_my_items", fail_my_items)
    _connecter(client)

    response = client.get("/mes-objets")

    assert response.status_code == 503
    assert "Objets indisponibles." in response.text
    assert "Vous ne possédez aucun objet pour le moment." not in response.text


def test_ac_05_1_erreur_api_rappels_ne_masque_pas_une_erreur(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        api_client,
        "get_dashboard",
        lambda token: _dashboard(
            emprunts_actifs=2,
            objets_possedes=1,
            objets=[{"id": 12, "titre": "Vélo", "disponible": True}],
        ),
    )

    def fail_reminders(token: str) -> list[dict[str, Any]]:
        raise ApiError(503, "Rappels indisponibles.")

    monkeypatch.setattr(api_client, "list_reservation_reminders", fail_reminders)
    _connecter(client)

    response = client.get("/")

    assert response.status_code == 503
    assert "Rappels indisponibles." in response.text
    assert "Emprunts actifs" not in response.text
    assert "Vélo" not in response.text
    assert "Vous ne possédez aucun objet pour le moment." not in response.text


def test_ac_05_2_erreur_401_redirige_et_supprime_le_cookie(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unauthorized_dashboard(token: str) -> dict[str, Any]:
        raise ApiError(401, "Authentification invalide.")

    monkeypatch.setattr(api_client, "get_dashboard", unauthorized_dashboard)
    _connecter(client)

    response = client.get("/", follow_redirects=False)
    set_cookie = response.headers["set-cookie"]

    assert response.status_code == 303
    assert response.headers["location"] == "/connexion?suivant=%2F"
    assert "access_token" in set_cookie
    assert "Max-Age=0" in set_cookie
