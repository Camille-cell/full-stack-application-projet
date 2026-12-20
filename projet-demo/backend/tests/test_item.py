# tests/test_item.py
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.models.item import Item
from app.core.exceptions import AccesRefuse
from app.services.item import ItemService
import pytest


def create_test_item(db, owner: User, titre: str, description: str = "Description") -> Item:
    item = Item(
        owner_id=owner.id,
        titre=titre,
        description=description,
        tarif_jour=10.0,
    )
    db.add(item)
    db.flush()
    return item

def test_get_item(client: TestClient, item_velo: dict) -> None:
    response = client.get(f"/items/{item_velo['id']}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["titre"] == "Vélo de ville"

def test_create_item(client: TestClient) -> None:
    response = client.post("/items", json={
        "titre": "Vélo de montagne",
        "description": "Pour les sentiers escarpés",
        "tarif_jour": 12.0,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["titre"] == "Vélo de montagne"
    assert data["description"] == "Pour les sentiers escarpés"
    assert data["tarif_jour"] == 12.0

def test_get_item_inexistant(client:TestClient) -> None:
    response = client.get("/items/9999")
    assert response.status_code == 404

def test_update_item(client: TestClient, item_velo: dict) -> None:
    response = client.put(
        f"/items/{item_velo['id']}",
        json={
            "titre": "VTT",
            "description": "VTT tout terrain",
            "tarif_jour": 15.0,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["titre"] == "VTT"
    assert data["tarif_jour"] == 15.0

def test_patch_item(client: TestClient, item_velo: dict) -> None:
    response = client.patch(
        f"/items/{item_velo['id']}",
        json={"tarif_jour": 10.0},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["tarif_jour"] == 10.0
    assert data["titre"] == "Vélo de ville"

def test_delete_item(client: TestClient, item_velo: dict) -> None:
    response = client.delete(f"/items/{item_velo['id']}")

    assert response.status_code == 204

    response = client.get(f"/items/{item_velo['id']}")

    assert response.status_code == 404

def test_create_item_tarif_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "Test",
            "tarif_jour": -10,
        },
    )

    assert response.status_code == 422

def test_create_item_titre_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Ve",
            "description": "Test",
            "tarif_jour": 10,
        },
    )
    assert response.status_code == 422

def test_create_item_description_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "D" * 1001,
            "tarif_jour": 10,
        },
    )
    assert response.status_code == 422



def test_get_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_get_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_get_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_create_item_anonyme(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )
    assert response.status_code == 401


def test_create_item_proprietaire(
    client_alice: TestClient,
    alice: User,
) -> None:
    response = client_alice.post(
        "/items",
        json={
            "titre": "Vélo Alice",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == alice.id


def test_create_item_autre_utilisateur(
    client_bob: TestClient,
    bob: User,
) -> None:
    response = client_bob.post(
        "/items",
        json={
            "titre": "Vélo Bob",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == bob.id


def test_update_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Nouveau titre",
            "description": "Modification",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 401


def test_update_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Vélo modifié",
            "description": "Modification Alice",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 200


def test_update_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Vélo modifié par Bob",
            "description": "Modification interdite",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 403


def test_delete_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 401


def test_delete_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 204


def test_delete_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 403



def test_delete_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 401


def test_delete_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 204


def test_delete_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 403



def test_create_item_ignore_owner_id_envoye(
    client_alice: TestClient,
    alice: User,
    bob: User,
) -> None:
    response = client_alice.post(
        "/items",
        json={
            "titre": "Ordinateur",
            "description": "Ordinateur de test",
            "tarif_jour": 15.0,
            "owner_id": bob.id,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == alice.id
    assert response.json()["owner"]["id"] != bob.id


def test_supprimer_item_autre_utilisateur_refuse(
    db,
    alice: User,
    item_bob,
) -> None:
    service = ItemService(db)

    with pytest.raises(AccesRefuse):
        service.delete(
            item_id=item_bob.id,
            user_id=alice.id,
        )


def test_ac_01_1_recherche_partielle_dans_le_titre(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    trotinette = create_test_item(db, alice, "trotinette-bob")
    create_test_item(db, alice, "Vélo")

    response = anonymous_client.get("/items", params={"q": "troti"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [trotinette.id]


def test_ac_01_2_recherche_insensible_a_la_casse(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    trotinette = create_test_item(db, alice, "Trotinette électrique")

    lower = anonymous_client.get("/items", params={"q": "trotinette"})
    upper = anonymous_client.get("/items", params={"q": "TROTINETTE"})

    assert lower.status_code == 200
    assert upper.status_code == 200
    assert [item["id"] for item in lower.json()] == [trotinette.id]
    assert [item["id"] for item in upper.json()] == [trotinette.id]


def test_ac_01_3_recherche_ignore_la_description(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    create_test_item(
        db,
        alice,
        "Vélo",
        description="Une trotinette est disponible",
    )

    response = anonymous_client.get("/items", params={"q": "trotinette"})

    assert response.status_code == 200
    assert response.json() == []


def test_ac_01_4_recherche_vide_ou_espaces_retourne_tout(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    first = create_test_item(db, alice, "Premier")
    second = create_test_item(db, alice, "Second")

    responses = [
        anonymous_client.get("/items"),
        anonymous_client.get("/items", params={"q": ""}),
        anonymous_client.get("/items", params={"q": "   "}),
        anonymous_client.get("/items", params={"q": "  Premier  "}),
    ]

    assert all(response.status_code == 200 for response in responses)
    assert [item["id"] for item in responses[0].json()] == [first.id, second.id]
    assert [item["id"] for item in responses[1].json()] == [first.id, second.id]
    assert [item["id"] for item in responses[2].json()] == [first.id, second.id]
    assert [item["id"] for item in responses[3].json()] == [first.id]


def test_ac_01_5_pourcent_recherche_litterale(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    match = create_test_item(db, alice, "Kit 100%")
    create_test_item(db, alice, "Kit 100X")

    response = anonymous_client.get("/items", params={"q": "100%"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [match.id]


def test_ac_01_6_underscore_recherche_litterale(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    match = create_test_item(db, alice, "Multi_outil")
    create_test_item(db, alice, "MultiXoutil")

    response = anonymous_client.get("/items", params={"q": "Multi_"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [match.id]


def test_caractere_echappement_recherche_litterale(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    match = create_test_item(db, alice, "Outil \\ spécial")
    create_test_item(db, alice, "Outil X spécial")

    response = anonymous_client.get("/items", params={"q": "\\"})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [match.id]


def test_ac_01_7_recherche_publique_identique_anonyme_connecte(
    db,
    alice: User,
    anonymous_client: TestClient,
    client_alice: TestClient,
) -> None:
    match = create_test_item(db, alice, "trotinette-bob")
    create_test_item(db, alice, "Vélo")

    anonymous = anonymous_client.get("/items", params={"q": "trotinette"})
    authenticated = client_alice.get("/items", params={"q": "trotinette"})

    assert anonymous.status_code == 200
    assert authenticated.status_code == 200
    assert anonymous.json() == authenticated.json()
    assert [item["id"] for item in anonymous.json()] == [match.id]


def test_ac_02_1_parcours_pages_sans_perte_ni_doublon(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    expected_all = [
        create_test_item(db, alice, "Trotinette A"),
        create_test_item(db, alice, "Vélo B"),
        create_test_item(db, alice, "Trotinette C"),
        create_test_item(db, alice, "Camion D"),
        create_test_item(db, alice, "Trotinette E"),
    ]
    expected_search = [
        item for item in expected_all if "trotinette" in item.titre.lower()
    ]

    for search, expected in ((None, expected_all), ("trotinette", expected_search)):
        actual_ids: list[int] = []
        for skip in range(0, len(expected) + 2, 2):
            params: dict[str, int | str] = {"skip": skip, "limit": 2}
            if search is not None:
                params["q"] = search

            response = anonymous_client.get("/items", params=params)

            assert response.status_code == 200
            actual_ids.extend(item["id"] for item in response.json())

        expected_ids = [item.id for item in expected]
        assert actual_ids == expected_ids
        assert len(actual_ids) == len(set(actual_ids))


def test_ac_02_3_offset_hors_plage_retourne_aucun_resultat(
    db,
    alice: User,
    anonymous_client: TestClient,
) -> None:
    create_test_item(db, alice, "Premier")
    create_test_item(db, alice, "Second")

    response = anonymous_client.get(
        "/items",
        params={"skip": 20, "limit": 2},
    )

    assert response.status_code == 200
    assert response.json() == []


def test_ac_04_2_mes_objets_refuse_les_requetes_anonymes(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.get("/items/mes")

    assert response.status_code == 401


def test_ac_04_3_mes_objets_filtre_le_proprietaire_et_pagine(
    db,
    alice: User,
    bob: User,
    client_alice: TestClient,
) -> None:
    first = create_test_item(db, alice, "Premier objet")
    first.disponible = False
    second = create_test_item(db, alice, "Second objet")
    create_test_item(db, bob, "Objet de Bob")

    first_page = client_alice.get(
        "/items/mes",
        params={"skip": 0, "limit": 1},
    )
    second_page = client_alice.get(
        "/items/mes",
        params={"skip": 1, "limit": 1, "owner_id": bob.id},
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200
    assert [item["id"] for item in first_page.json()] == [second.id]
    assert [item["id"] for item in second_page.json()] == [first.id]
    assert second_page.json()[0]["disponible"] is False


@pytest.mark.parametrize(
    "params",
    [{"skip": -1}, {"limit": 0}, {"limit": 101}],
)
def test_ac_04_3_mes_objets_valide_les_limites_de_pagination(
    client_alice: TestClient,
    params: dict[str, int],
) -> None:
    response = client_alice.get("/items/mes", params=params)

    assert response.status_code == 422
