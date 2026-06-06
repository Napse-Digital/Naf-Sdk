"""Unit tests for contract-first FastAPI routes.

Responsibility: ensure the API exposes status, memory and connector contracts
without embedding runtime agent decisions in the web layer.
"""

import pytest
from fastapi.testclient import TestClient
from naf_api.app import create_app

pytestmark = pytest.mark.unit

HTTP_OK = 200


def test_status_route_exposes_internal_and_frontend_names():
    client = TestClient(create_app())

    response = client.get("/v1/status")

    assert response.status_code == HTTP_OK
    assert response.json()["internal_name"] == "NAF SDK"
    assert response.json()["frontend_branding"] == "Napse"


def test_memory_backend_route_lists_authorized_stores():
    client = TestClient(create_app())

    response = client.get("/v1/memory/backends")

    assert response.status_code == HTTP_OK
    assert [backend["id"] for backend in response.json()["backends"]] == [
        "postgres",
        "redis",
        "qdrant",
        "neo4j",
    ]


def test_connectors_route_marks_adapters_as_planned():
    client = TestClient(create_app())

    response = client.get("/v1/connectors")

    assert response.status_code == HTTP_OK
    connectors = {connector["id"]: connector for connector in response.json()["connectors"]}
    assert connectors["whatsapp-business"]["implementation_status"] == "planned_adapter"
