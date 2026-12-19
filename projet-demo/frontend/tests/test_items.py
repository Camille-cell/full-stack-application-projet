from html.parser import HTMLParser

from fastapi.testclient import TestClient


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
