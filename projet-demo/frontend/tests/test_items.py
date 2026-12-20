from html.parser import HTMLParser

import pytest
from fastapi.testclient import TestClient

from app.auth import csrf_token_for
from app.routers import items as items_router
from app.routers import reservations as reservations_router


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href is not None:
            self.links.append(("".join(self._text).strip(), self._href))
            self._href = None


def parse_links(html: str) -> list[tuple[str, str]]:
    parser = LinkParser()
    parser.feed(html)
    return parser.links


def make_items(count: int) -> list[dict[str, int | str | bool]]:
    return [
        {
            "id": item_id,
            "titre": f"Objet {item_id}",
            "tarif_jour": 10,
            "disponible": True,
        }
        for item_id in range(1, count + 1)
    ]


def test_catalogue_vide_affiche_son_message(
    client: TestClient,
    mock_list_items,
) -> None:
    mock_list_items([])

    response = client.get("/items")

    assert response.status_code == 200
    assert "Aucune annonce disponible pour le moment." in response.text
    assert "Aucune annonce ne correspond à votre recherche." not in response.text


def test_recherche_sans_resultat_affiche_son_message(
    client: TestClient,
    mock_list_items,
) -> None:
    mock_list_items([])

    response = client.get("/items", params={"q": "vélo"})

    assert response.status_code == 200
    assert "Aucune annonce ne correspond à votre recherche." in response.text
    assert "Aucune annonce disponible pour le moment." not in response.text


def test_page_hors_limites_propose_retour_sans_precedente(
    client: TestClient,
    mock_list_items,
) -> None:
    calls = mock_list_items([])

    response = client.get("/items", params={"page": 3})

    links = dict(parse_links(response.text))
    assert response.status_code == 200
    assert "Cette page ne contient aucune annonce." in response.text
    assert links["Retour à la première page"] == "/items?page=1"
    assert "Précédente" not in links
    assert calls == [(21, 40, None)]


def test_page_hors_limites_conserve_la_recherche_sans_precedente(
    client: TestClient,
    mock_list_items,
) -> None:
    mock_list_items([])

    response = client.get("/items", params={"q": "vélo", "page": 3})

    links = dict(parse_links(response.text))
    assert response.status_code == 200
    assert links["Retour à la première page"] == "/items?page=1&q=v%C3%A9lo"
    assert "Précédente" not in links


def test_pagination_conserve_la_recherche_et_masque_precedente_en_premiere_page(
    client: TestClient,
    mock_list_items,
) -> None:
    calls = mock_list_items(make_items(21))

    middle_page = client.get("/items", params={"q": "vélo", "page": 2})
    middle_links = dict(parse_links(middle_page.text))

    assert middle_page.status_code == 200
    assert middle_links["Précédente"] == "/items?page=1&q=v%C3%A9lo"
    assert middle_links["Suivante"] == "/items?page=3&q=v%C3%A9lo"
    assert middle_page.text.count("<tr>") == 21
    assert calls == [(21, 20, "vélo")]

    first_page = client.get("/items", params={"q": "vélo"})
    first_links = dict(parse_links(first_page.text))

    assert first_page.status_code == 200
    assert "Précédente" not in first_links
    assert first_links["Suivante"] == "/items?page=2&q=v%C3%A9lo"

def test_derniere_page_ne_propose_pas_de_suivante(
    client: TestClient,
    mock_list_items,
) -> None:
    calls = mock_list_items(make_items(5))

    response = client.get("/items", params={"q": "vélo", "page": 3})

    links = dict(parse_links(response.text))

    assert response.status_code == 200
    assert "Précédente" in links
    assert "Suivante" not in links
    assert links["Précédente"] == "/items?page=2&q=v%C3%A9lo"
    assert calls == [(21, 40, "vélo")]


def test_cloture_fiche_objet_avec_jeton_csrf_valide(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    token = "jeton-de-session"
    appels: list[tuple[str, int]] = []

    monkeypatch.setattr(
        items_router.api_client,
        "get_item",
        lambda item_id: {
            "id": 34,
            "titre": "Vélo",
            "description": None,
            "tarif_jour": 10,
            "disponible": True,
            "owner": {"id": 1},
        },
    )
    monkeypatch.setattr(
        items_router.api_client,
        "get_current_user",
        lambda access_token: {"id": 1},
    )
    monkeypatch.setattr(
        items_router.api_client,
        "list_active_item_reservations",
        lambda token, item_id: [
            {
                "id": 12,
                "date_debut": "2027-01-10",
                "date_fin": "2027-01-15",
                "statut": "active",
            }
        ],
    )
    monkeypatch.setattr(
        items_router.api_client,
        "get_reputation",
        lambda token, preteur_id: {
            "nombre_avis": 0,
            "moyenne": None,
            "avis": [],
        },
    )

    def close_reservation(access_token: str, reservation_id: int) -> dict:
        appels.append((access_token, reservation_id))
        return {}

    monkeypatch.setattr(
        reservations_router.api_client,
        "close_reservation",
        close_reservation,
    )
    client.cookies.set("access_token", token)

    detail = client.get("/items/34")
    response = client.post(
        "/reservations/12/cloturer",
        data={
            "item_id": "34",
            "csrf_token": csrf_token_for(token),
        },
        follow_redirects=False,
    )

    assert detail.status_code == 200
    assert 'name="csrf_token"' in detail.text
    assert response.status_code == 303
    assert response.headers["location"] == "/items/34?cloture=ok"
    assert appels == [(token, 12)]


@pytest.mark.parametrize(
    "submitted_token",
    [None, "jeton-invalide", csrf_token_for("autre-session")],
    ids=["absent", "invalide", "incoherent"],
)
def test_cloture_fiche_objet_refuse_jeton_csrf_absent_ou_invalide(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    submitted_token: str | None,
) -> None:
    appels: list[tuple[str, int]] = []

    def close_reservation(access_token: str, reservation_id: int) -> dict:
        appels.append((access_token, reservation_id))
        return {}

    monkeypatch.setattr(
        reservations_router.api_client,
        "close_reservation",
        close_reservation,
    )
    client.cookies.set("access_token", "jeton-de-session")
    data = {"item_id": "34"}
    if submitted_token is not None:
        data["csrf_token"] = submitted_token

    response = client.post("/reservations/12/cloturer", data=data)

    assert response.status_code == 403
    assert appels == []


def test_ac_02_2_page_mes_objets_affiche_tous_les_objets_et_disponibilite(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    items = [
        {"id": 12, "titre": "Vélo", "disponible": True},
        {"id": 13, "titre": "Perceuse", "disponible": False},
    ]
    monkeypatch.setattr(
        items_router.api_client,
        "list_my_items",
        lambda **kwargs: items,
    )
    client.cookies.set("access_token", "jeton-de-test")

    response = client.get("/mes-objets")

    assert response.status_code == 200
    assert "Vélo" in response.text
    assert "Perceuse" in response.text
    assert "Disponible" in response.text
    assert "Indisponible" in response.text
    assert 'href="/items/12"' in response.text
    assert 'href="/items/13"' in response.text


def test_ac_04_1_page_mes_objets_transmet_jeton_sans_identifiant(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    appels: list[tuple[str, int, int]] = []

    def list_my_items(token: str, limit: int, skip: int) -> list[dict]:
        appels.append((token, limit, skip))
        return []

    monkeypatch.setattr(
        items_router.api_client,
        "list_my_items",
        list_my_items,
    )
    client.cookies.set("access_token", "jeton-prive")

    response = client.get("/mes-objets")

    assert response.status_code == 200
    assert appels == [("jeton-prive", 21, 0)]


def test_ac_04_2_page_mes_objets_redirige_visiteur_vers_connexion(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    appels: list[str] = []
    monkeypatch.setattr(
        items_router.api_client,
        "list_my_items",
        lambda **kwargs: appels.append("appel"),
    )

    response = client.get("/mes-objets", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/connexion?suivant=/mes-objets"
    assert appels == []


def test_page_mes_objets_pagine_sans_omettre_les_objets(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    appels: list[tuple[int, int]] = []

    def list_my_items(token: str, limit: int, skip: int) -> list[dict]:
        appels.append((limit, skip))
        return [
            {
                "id": item_id,
                "titre": f"Objet {item_id}",
                "disponible": item_id % 2 == 0,
            }
            for item_id in range(skip + 1, min(skip + limit, 21) + 1)
        ]

    monkeypatch.setattr(
        items_router.api_client,
        "list_my_items",
        list_my_items,
    )
    client.cookies.set("access_token", "jeton-de-test")

    first_page = client.get("/mes-objets")
    second_page = client.get("/mes-objets?page=2")

    assert first_page.status_code == 200
    assert "Objet 1" in first_page.text
    assert "Objet 20" in first_page.text
    assert "Objet 21" not in first_page.text
    assert 'href="/mes-objets?page=2"' in first_page.text
    assert second_page.status_code == 200
    assert "Objet 21" in second_page.text
    assert "Précédente" in second_page.text
    assert appels == [(21, 0), (21, 20)]


def test_page_mes_objets_affiche_un_message_si_liste_vide(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        items_router.api_client,
        "list_my_items",
        lambda **kwargs: [],
    )
    client.cookies.set("access_token", "jeton-de-test")

    response = client.get("/mes-objets")

    assert response.status_code == 200
    assert "Vous ne possédez aucun objet pour le moment." in response.text
