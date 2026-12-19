import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from sqlalchemy import Connection, Engine, create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError


def _database_identity(url: str) -> tuple[str, str | None, int | None, str | None]:
    parsed = make_url(url)
    backend = parsed.get_backend_name()
    port = parsed.port
    if backend == "postgresql" and port is None:
        port = 5432
    return backend, parsed.host, port, parsed.database


@pytest.fixture(scope="module")
def migration_engine() -> Iterator[Engine]:
    migration_url = os.environ.get("MIGRATION_TEST_DATABASE_URL", "").strip()
    if not migration_url:
        pytest.fail(
            "MIGRATION_TEST_DATABASE_URL doit désigner la base dédiée aux tests "
            "de migration.",
            pytrace=False,
        )

    identity = _database_identity(migration_url)
    if identity[0] != "postgresql":
        pytest.fail(
            "MIGRATION_TEST_DATABASE_URL doit pointer vers PostgreSQL.",
            pytrace=False,
        )

    for variable in ("DATABASE_URL", "TEST_DATABASE_URL"):
        other_url = os.environ.get(variable)
        if not other_url:
            pytest.fail(
                f"{variable} doit être défini pour vérifier l'isolation "
                "de la base de migration.",
                pytrace=False,
            )
        if identity == _database_identity(other_url):
            pytest.fail(
                f"MIGRATION_TEST_DATABASE_URL ne doit pas désigner la base "
                f"{variable}.",
                pytrace=False,
            )

    engine = create_engine(migration_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def migration_connection(migration_engine: Engine) -> Iterator[Connection]:
    if not inspect(migration_engine).has_table("avis"):
        pytest.fail(
            "La migration avis doit être appliquée à "
            "MIGRATION_TEST_DATABASE_URL avant ces tests.",
            pytrace=False,
        )

    connection = migration_engine.connect()
    transaction = connection.begin()
    try:
        yield connection
    finally:
        transaction.rollback()
        connection.close()


def _create_entities(connection: Connection) -> dict[str, int]:
    suffix = uuid4().hex

    emprunteur_id = connection.execute(
        text(
            "INSERT INTO users (email, password_hash, display_name) "
            "VALUES (:email, 'test-hash', 'Emprunteur') RETURNING id"
        ),
        {"email": f"emprunteur-{suffix}@test.invalid"},
    ).scalar_one()
    preteur_id = connection.execute(
        text(
            "INSERT INTO users (email, password_hash, display_name) "
            "VALUES (:email, 'test-hash', 'Prêteur') RETURNING id"
        ),
        {"email": f"preteur-{suffix}@test.invalid"},
    ).scalar_one()
    item_id = connection.execute(
        text(
            "INSERT INTO items "
            "(owner_id, titre, tarif_jour, disponible) "
            "VALUES (:owner_id, 'Objet de test', 1, TRUE) RETURNING id"
        ),
        {"owner_id": preteur_id},
    ).scalar_one()
    reservation_id = connection.execute(
        text(
            "INSERT INTO reservations "
            "(item_id, borrower_id, date_debut, date_fin, statut) "
            "VALUES (:item_id, :borrower_id, '2099-01-01', '2099-01-02', "
            "'terminee') RETURNING id"
        ),
        {"item_id": item_id, "borrower_id": emprunteur_id},
    ).scalar_one()

    return {
        "emprunteur_id": emprunteur_id,
        "preteur_id": preteur_id,
        "item_id": item_id,
        "reservation_id": reservation_id,
    }



def _insert_avis(
    connection: Connection,
    entities: dict[str, int],
    *,
    reservation_id: int | None = None,
    emprunteur_id: int | None = None,
    preteur_id: int | None = None,
    note: int = 5,
) -> int:
    return connection.execute(
        text(
            "INSERT INTO avis "
            "(reservation_id, emprunteur_id, preteur_id, note, commentaire, "
            "emprunteur_display_name_snapshot, "
            "preteur_display_name_snapshot) "
            "VALUES (:reservation_id, :emprunteur_id, :preteur_id, :note, "
            "'Avis de test', 'Emprunteur conservé', 'Prêteur conservé') "
            "RETURNING id"
        ),
        {
            "reservation_id": (
                entities["reservation_id"]
                if reservation_id is None
                else reservation_id
            ),
            "emprunteur_id": (
                entities["emprunteur_id"]
                if emprunteur_id is None
                else emprunteur_id
            ),
            "preteur_id": (
                entities["preteur_id"] if preteur_id is None else preteur_id
            ),
            "note": note,
        },
    ).scalar_one()


def _assert_integrity_error(
    connection: Connection,
    statement: str,
    parameters: dict[str, object],
) -> None:
    savepoint = connection.begin_nested()
    try:
        with pytest.raises(IntegrityError):
            connection.execute(text(statement), parameters)
    finally:
        savepoint.rollback()


def test_avis_migration_declares_expected_constraints(
    migration_engine: Engine,
) -> None:
    inspector = inspect(migration_engine)
    assert inspector.has_table("avis")

    unique_constraints = inspector.get_unique_constraints("avis")
    assert any(
        constraint["column_names"] == ["reservation_id"]
        for constraint in unique_constraints
    )

    check_constraints = inspector.get_check_constraints("avis")
    assert any(
        constraint["name"] == "ck_avis_note_between_1_and_5"
        and "note >= 1" in constraint["sqltext"]
        and "note <= 5" in constraint["sqltext"]
        for constraint in check_constraints
)

    foreign_keys = inspector.get_foreign_keys("avis")
    assert {
        (
            tuple(foreign_key["constrained_columns"]),
            foreign_key["referred_table"],
            tuple(foreign_key["referred_columns"]),
        )
        for foreign_key in foreign_keys
    } == {
        (("reservation_id",), "reservations", ("id",)),
        (("emprunteur_id",), "users", ("id",)),
    }

    assert all(
        foreign_key.get("options", {}).get("ondelete", "").upper() == "SET NULL"
        for foreign_key in foreign_keys
    )
    columns = {
        column["name"]: column for column in inspector.get_columns("avis")
    }

    assert columns["reservation_id"]["nullable"]
    assert columns["emprunteur_id"]["nullable"]
    assert not columns["preteur_id"]["nullable"]
    assert columns["commentaire"]["nullable"]

    assert not columns["emprunteur_display_name_snapshot"]["nullable"]
    assert not columns["preteur_display_name_snapshot"]["nullable"]

    assert any(
        index["column_names"] == ["preteur_id"]
        for index in inspector.get_indexes("avis")
    )


def test_avis_migration_rejects_duplicate_reservation(
    migration_connection: Connection,
) -> None:
    entities = _create_entities(migration_connection)
    _insert_avis(migration_connection, entities)

    _assert_integrity_error(
        migration_connection,
        "INSERT INTO avis "
        "(reservation_id, emprunteur_id, preteur_id, note, "
        "emprunteur_display_name_snapshot, preteur_display_name_snapshot) "
        "VALUES (:reservation_id, :emprunteur_id, :preteur_id, 4, 'Autre', 'Prêteur conservé')",
        entities,
    )


@pytest.mark.parametrize("note", [0, 6])
def test_avis_migration_enforces_note_check(
    migration_connection: Connection,
    note: int,
) -> None:
    entities = _create_entities(migration_connection)
    parameters = {**entities, "note": note}

    _assert_integrity_error(
        migration_connection,
        "INSERT INTO avis "
        "(reservation_id, emprunteur_id, preteur_id, note, "
        "emprunteur_display_name_snapshot, preteur_display_name_snapshot) "
        "VALUES (:reservation_id, :emprunteur_id, :preteur_id, :note, "
        "'Test', 'Prêteur conservé')",
        parameters,
    )


def test_avis_migration_rejects_invalid_foreign_keys(
    migration_connection: Connection,
) -> None:
    entities = _create_entities(migration_connection)
    invalid_id = -1

    for column in ("reservation_id", "emprunteur_id"):
        values = entities.copy()
        values[column] = invalid_id
        statement = (
            "INSERT INTO avis "
            "(reservation_id, emprunteur_id, preteur_id, note, "
            "emprunteur_display_name_snapshot, preteur_display_name_snapshot) "
            "VALUES (:reservation_id, :emprunteur_id, :preteur_id, "
            "5, 'Test', 'Prêteur conservé')"
        )
        _assert_integrity_error(migration_connection, statement, values)


@pytest.mark.parametrize(
    ("table", "entity_key", "expected_null_columns"),
    [
        ("reservations", "reservation_id", {"reservation_id"}),
        ("items", "item_id", {"reservation_id"}),
        (
            "users",
            "emprunteur_id",
            {"reservation_id", "emprunteur_id"},
        ),
       
    ],
)
def test_avis_migration_preserves_snapshot_after_linked_deletion(
    migration_connection: Connection,
    table: str,
    entity_key: str,
    expected_null_columns: set[str],
) -> None:
    entities = _create_entities(migration_connection)
    avis_id = _insert_avis(migration_connection, entities)
    linked_id = entities[entity_key]

    migration_connection.execute(
        text(f"DELETE FROM {table} WHERE id = :id"),
        {"id": linked_id},
    )

    avis = migration_connection.execute(
        text(
            "SELECT reservation_id, emprunteur_id, preteur_id, "
            "emprunteur_display_name_snapshot FROM avis WHERE id = :id"
        ),
        {"id": avis_id},
    ).mappings().one()
    assert avis["emprunteur_display_name_snapshot"] == "Emprunteur conservé"
    for column in expected_null_columns:
        assert avis[column] is None

def test_avis_migration_accepts_historical_preteur_id(
    migration_connection: Connection,
) -> None:
    entities = _create_entities(migration_connection)

    avis_id = _insert_avis(
        migration_connection,
        entities,
        preteur_id=-1,
    )

    avis = migration_connection.execute(
        text(
            "SELECT preteur_id, preteur_display_name_snapshot "
            "FROM avis WHERE id = :id"
        ),
        {"id": avis_id},
    ).mappings().one()

    assert avis["preteur_id"] == -1
    assert avis["preteur_display_name_snapshot"] == "Prêteur conservé"

def test_avis_migration_preserves_preteur_after_user_deletion(
    migration_connection: Connection,
) -> None:
    entities = _create_entities(migration_connection)
    avis_id = _insert_avis(migration_connection, entities)

    preteur_id = entities["preteur_id"]

    migration_connection.execute(
        text("DELETE FROM users WHERE id = :id"),
        {"id": preteur_id},
    )

    avis = migration_connection.execute(
        text(
            "SELECT reservation_id, preteur_id, "
            "preteur_display_name_snapshot "
            "FROM avis WHERE id = :id"
        ),
        {"id": avis_id},
    ).mappings().one()

    assert avis["reservation_id"] is None
    assert avis["preteur_id"] == preteur_id
    assert avis["preteur_display_name_snapshot"] == "Prêteur conservé"