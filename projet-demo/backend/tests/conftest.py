# tests/conftest.py
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.main import app
from app.core.config import settings
from app.core.security import hash_password, create_access_token
from app.models.base import Base
from app.db.session import get_db
from app.models.user import User
from app.models.item import Item
from app.models.reservation import Reservation



test_engine = create_engine(
    settings.test_database_url,
    pool_pre_ping=True,
)


@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    """Crée les tables avant les tests."""

    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db(prepare_test_database) -> Iterator[Session]:

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    def override_get_db():
        yield session

    # Conserver les éventuelles autres dépendances remplacées
    original_overrides = app.dependency_overrides.copy()

    # Toutes les routes utilisent cette session de test
    app.dependency_overrides[get_db] = override_get_db

    yield session

    session.close()
    transaction.rollback()
    connection.close()

    # Restaurer les dépendances précédentes
    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)



@pytest.fixture
def alice(db: Session) -> User:

    user = User(
        email="alice@test.fr",
        password_hash=hash_password("MotDePasseAlice123!"),
        display_name="Alice",
    )

    db.add(user)
    db.flush()

    return user


@pytest.fixture
def bob(db: Session) -> User:

    user = User(
        email="bob@test.fr",
        password_hash=hash_password("MotDePasseBob123!"),
        display_name="Bob",
    )

    db.add(user)
    db.flush()

    return user


@pytest.fixture
def client_alice(alice: User) -> TestClient:
    """Client authentifié avec le token d'Alice."""

    token = create_access_token(alice.id)

    return TestClient(
        app,
        headers={
            "Authorization": f"Bearer {token}"
        },
    )


@pytest.fixture
def client_bob(bob: User) -> TestClient:
    """Client authentifié avec le token de Bob."""

    token = create_access_token(bob.id)

    return TestClient(
        app,
        headers={
            "Authorization": f"Bearer {token}"
        },
    )


@pytest.fixture
def anonymous_client(db: Session) -> TestClient:
    """Client sans authentification."""

    return TestClient(app)


# Alias pour conserver la compatibilité avec les anciens tests
@pytest.fixture
def client(client_alice: TestClient) -> TestClient:
    return client_alice

@pytest.fixture
def item_velo(client_alice: TestClient) -> dict:
    """Crée un objet appartenant à Alice via l'API."""

    response = client_alice.post(
        "/items",
        json={
            "titre": "Vélo de ville",
            "description": "Trois vitesses",
            "tarif_jour": 8.5,
        },
    )

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def item_bob(db: Session, bob: User) -> Item:
    """Crée directement un objet appartenant à Bob."""

    item = Item(
        owner_id=bob.id,
        titre="VTT de Bob",
        description="Vélo tout terrain",
        tarif_jour=12.0,
    )

    db.add(item)
    db.flush()

    return item

@pytest.fixture
def reservation_active(
    client_bob: TestClient,
    item_velo: dict,
) -> dict:
    """Crée une réservation active."""

    response = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-01-10",
            "date_fin": "2027-01-15",
        },
    )

    assert response.status_code == 201

    return response.json()

@pytest.fixture
def charlie(db: Session) -> User:
    user = User(
        email="charlie@test.fr",
        password_hash=hash_password("MotDePasseCharlie123!"),
        display_name="Charlie",
    )
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def client_charlie(charlie: User) -> TestClient:
    token = create_access_token(charlie.id)
    return TestClient(
        app,
        headers={"Authorization": f"Bearer {token}"},
    )