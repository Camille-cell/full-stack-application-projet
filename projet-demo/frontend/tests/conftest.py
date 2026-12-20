import os
from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("API_BASE_URL", "http://backend")

from app.main import app
from app.routers import items as items_router
from app.routers import reservations as reservations_router


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def mock_list_items(monkeypatch: pytest.MonkeyPatch) -> Callable[..., list[tuple[int, int, str | None]]]:
    def configure(items: list[dict[str, Any]]) -> list[tuple[int, int, str | None]]:
        calls: list[tuple[int, int, str | None]] = []

        def list_items(
            *,
            limit: int,
            skip: int,
            q: str | None = None,
        ) -> list[dict[str, Any]]:
            calls.append((limit, skip, q))
            return items

        monkeypatch.setattr(items_router.api_client, "list_items", list_items)
        return calls

    return configure


@pytest.fixture
def mock_list_reservation_reminders(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[[list[dict[str, Any]]], list[str]]:
    def configure(reminders: list[dict[str, Any]]) -> list[str]:
        calls: list[str] = []

        def list_reservation_reminders(token: str) -> list[dict[str, Any]]:
            calls.append(token)
            return reminders

        monkeypatch.setattr(
            reservations_router.api_client,
            "list_reservation_reminders",
            list_reservation_reminders,
        )
        return calls

    return configure
