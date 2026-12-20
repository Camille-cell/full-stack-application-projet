from datetime import date, datetime

from fastapi.testclient import TestClient
from sqlalchemy import func, inspect, select
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import NO_VALUE

from app.models.item import Item
from app.models.reservation import Reservation
from app.models.user import User
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository


def create_item(
    db: Session,
    owner: User,
    titre: str,
    *,
    disponible: bool = True,
    created_at: datetime | None = None,
) -> Item:
    item = Item(
        owner_id=owner.id,
        titre=titre,
        description="Description",
        tarif_jour=10,
        disponible=disponible,
    )
    if created_at is not None:
        item.created_at = created_at
    db.add(item)
    db.flush()
    return item


def create_reservation(
    db: Session,
    item: Item,
    borrower: User,
    statut: str,
    *,
    date_debut: date = date(2027, 1, 10),
    date_fin: date = date(2027, 1, 15),
) -> Reservation:
    reservation = Reservation(
        item_id=item.id,
        borrower_id=borrower.id,
        date_debut=date_debut,
        date_fin=date_fin,
        statut=statut,
    )
    db.add(reservation)
    db.flush()
    return reservation


def test_ac_01_2_borrower_counts_active_and_finished_separately(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    item = create_item(db, bob, "Objet de Bob")
    create_reservation(
        db,
        item,
        alice,
        "active",
        date_debut=date(2028, 1, 10),
        date_fin=date(2028, 1, 15),
    )
    create_reservation(
        db,
        item,
        alice,
        "active",
        date_debut=date(2026, 1, 10),
        date_fin=date(2026, 1, 15),
    )
    create_reservation(
        db,
        item,
        alice,
        "terminee",
        date_debut=date(2027, 1, 10),
        date_fin=date(2027, 1, 15),
    )
    create_reservation(
        db,
        item,
        alice,
        "annulee",
        date_debut=date(2027, 1, 10),
        date_fin=date(2027, 1, 15),
    )

    counts = ReservationRepository(db).count_statuses_for_borrower(alice.id)

    assert counts == {"active": 2, "terminee": 1}


def test_ac_01_3_owner_counts_reservations_separately(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    owned = create_item(db, alice, "Objet d'Alice")
    other = create_item(db, bob, "Objet de Bob")
    create_reservation(db, owned, bob, "active")
    create_reservation(db, owned, bob, "terminee")
    create_reservation(db, owned, alice, "active")
    create_reservation(db, owned, bob, "annulee")
    create_reservation(db, other, bob, "active")
    create_reservation(db, other, bob, "terminee")

    counts = ReservationRepository(db).count_statuses_for_owner(alice.id)

    assert counts == {"active": 2, "terminee": 1}


def test_ac_01_7_same_object_reservations_count_individually(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    item = create_item(db, bob, "Objet partage")
    create_reservation(db, item, alice, "active")
    create_reservation(db, item, alice, "active")
    create_reservation(db, item, alice, "terminee")

    counts = ReservationRepository(db).count_statuses_for_borrower(alice.id)

    assert counts == {"active": 2, "terminee": 1}


def test_ac_02_1_owner_count_includes_available_and_unavailable(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    create_item(db, alice, "Disponible", disponible=True)
    create_item(db, alice, "Indisponible", disponible=False)
    create_item(db, bob, "Autre proprietaire")

    assert ItemRepository(db).count_for_owner(alice.id) == 2


def test_ac_02_2_owner_list_is_paginated_and_stable(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    same_date = datetime(2027, 1, 1, 12, 0)
    first = create_item(db, alice, "Premier", created_at=same_date)
    second = create_item(db, alice, "Second", created_at=same_date)
    create_item(db, bob, "Objet de Bob")

    repository = ItemRepository(db)
    page_one = repository.list_for_owner(alice.id, skip=0, limit=1)
    page_two = repository.list_for_owner(alice.id, skip=1, limit=1)

    assert [item.id for item in page_one] == [second.id]
    assert [item.id for item in page_two] == [first.id]


def test_ac_02_2_owner_list_eagerly_loads_owner_for_serialization(
    db: Session,
    alice: User,
) -> None:
    create_item(db, alice, "Premier")
    create_item(db, alice, "Second")

    items = ItemRepository(db).list_for_owner(alice.id)

    assert len(items) == 2
    assert all(
        inspect(item).attrs.owner.loaded_value is not NO_VALUE
        for item in items
    )


def test_ac_01_8_deleted_owner_reservations_are_absent(
    db: Session,
    alice: User,
    bob: User,
) -> None:
    owned = create_item(db, alice, "Objet supprime")
    create_reservation(db, owned, bob, "active")

    db.delete(owned)
    db.flush()

    counts = ReservationRepository(db).count_statuses_for_owner(alice.id)
    assert counts == {"active": 0, "terminee": 0}


def test_ac_01_8_deleting_user_keeps_remaining_dashboard_consistent(
    db: Session,
    alice: User,
    bob: User,
    client_bob: TestClient,
) -> None:
    alice_item = create_item(db, alice, "Objet d'Alice")
    bob_item = create_item(db, bob, "Objet de Bob")
    create_reservation(db, alice_item, bob, "active")
    create_reservation(db, bob_item, alice, "terminee")

    db.delete(alice)
    db.flush()

    assert db.get(User, alice.id) is None
    assert db.scalar(select(func.count(Item.id))) == 1
    assert db.scalar(select(func.count(Reservation.id))) == 0

    response = client_bob.get("/dashboard")

    assert response.status_code == 200
    assert response.json() == {
        "emprunts_actifs": 0,
        "emprunts_termines": 0,
        "prets_actifs": 0,
        "prets_termines": 0,
        "objets_possedes": 1,
        "objets": [
            {
                "id": bob_item.id,
                "titre": "Objet de Bob",
                "disponible": True,
            }
        ],
    }


def test_ac_04_1_dashboard_returns_only_personal_data(
    db: Session,
    alice: User,
    bob: User,
    client_alice: TestClient,
) -> None:
    alice_item = create_item(db, alice, "Objet Alice", disponible=False)
    bob_item = create_item(db, bob, "Objet Bob")
    create_reservation(db, bob_item, alice, "active")
    create_reservation(db, alice_item, bob, "terminee")
    create_reservation(db, bob_item, bob, "active")

    response = client_alice.get("/dashboard")

    assert response.status_code == 200
    assert response.json() == {
        "emprunts_actifs": 1,
        "emprunts_termines": 0,
        "prets_actifs": 0,
        "prets_termines": 1,
        "objets_possedes": 1,
        "objets": [
            {
                "id": alice_item.id,
                "titre": "Objet Alice",
                "disponible": False,
            }
        ],
    }


def test_ac_04_2_dashboard_refuses_anonymous_requests(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.get("/dashboard")

    assert response.status_code == 401


def test_ac_04_3_dashboard_ignores_supplied_user_identifier(
    db: Session,
    alice: User,
    bob: User,
    client_alice: TestClient,
) -> None:
    alice_item = create_item(db, alice, "Objet Alice")
    create_item(db, bob, "Objet Bob")

    response = client_alice.get("/dashboard", params={"user_id": bob.id})

    assert response.status_code == 200
    assert response.json()["objets_possedes"] == 1
    assert [item["id"] for item in response.json()["objets"]] == [alice_item.id]


def test_ac_02_1_dashboard_counts_available_and_unavailable_items(
    db: Session,
    alice: User,
    client_alice: TestClient,
) -> None:
    create_item(db, alice, "Disponible", disponible=True)
    create_item(db, alice, "Indisponible", disponible=False)

    response = client_alice.get("/dashboard")

    assert response.status_code == 200
    assert response.json()["objets_possedes"] == 2
    assert {item["disponible"] for item in response.json()["objets"]} == {
        True,
        False,
    }
