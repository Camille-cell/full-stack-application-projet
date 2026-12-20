import pytest
from sqlalchemy import func, select

from app.models.avis import Avis
from app.models.item import Item
from app.models.reservation import Reservation
from app.models.user import User
from app.seed import DEMO_ACCOUNTS, seed_demo_data


def test_seed_demo_data_is_idempotent(db):
    seed_demo_data(db)
    seed_demo_data(db)

    assert db.scalar(
        select(func.count(User.id)).where(
            User.email.in_([account["email"] for account in DEMO_ACCOUNTS])
        )
    ) == 3
    assert db.scalar(select(func.count(Item.id))) == 6
    assert db.scalar(select(func.count(Reservation.id))) == 3
    assert db.scalar(select(func.count(Avis.id))) == 1


@pytest.mark.parametrize("account", DEMO_ACCOUNTS)
def test_seeded_demo_accounts_can_log_in(db, anonymous_client, account):
    seed_demo_data(db)

    response = anonymous_client.post(
        "/auth/login",
        data={
            "username": account["email"],
            "password": account["password"],
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
