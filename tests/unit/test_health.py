import pytest
from fastapi.testclient import TestClient
from naf_api.app import create_app
from starlette.status import HTTP_200_OK

pytestmark = pytest.mark.unit

client = TestClient(create_app())


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == HTTP_200_OK
    assert response.json() == {"status": "ok"}


def test_ready_returns_ready():
    response = client.get("/ready")
    assert response.status_code == HTTP_200_OK
    data = response.json()
    assert data["status"] == "ready"
    assert "checks" in data
