# tests/test_health.py
from fastapi.testclient import TestClient


def test_health_retourne_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200