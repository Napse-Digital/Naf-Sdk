"""Unit tests for the read-only /v1/memory/* API routes."""

import json

import pytest
from fastapi.testclient import TestClient
from naf_api.app import create_app
from naf_api.routes.memory import get_memory_store, get_napse_root
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryScope
from naf_sdk.memory import InMemoryMemoryStore

pytestmark = pytest.mark.unit

HTTP_OK = 200


def _item(item_id: str, content: str) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id="napse",
        repo_id="naf-sdk",
        scope=MemoryScope.SYSTEM,
        title=item_id,
        content=content,
        summary=content,
        source="test",
        agent_scope=AgentScope.SHARED,
    )


def _client_with_store(store: InMemoryMemoryStore) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_memory_store] = lambda: store
    return TestClient(app)


def test_search_memory_returns_items_from_injected_store():
    client = _client_with_store(InMemoryMemoryStore([_item("mem_1", "Graphify maps the repo")]))

    response = client.get("/v1/memory/search", params={"q": "graphify", "limit": 5})

    assert response.status_code == HTTP_OK
    assert [item["id"] for item in response.json()["items"]] == ["mem_1"]


def test_search_memory_filters_by_tenant():
    client = _client_with_store(InMemoryMemoryStore([_item("mem_1", "Graphify")]))

    response = client.get("/v1/memory/search", params={"q": "graphify", "tenant_id": "other"})

    assert response.status_code == HTTP_OK
    assert response.json()["items"] == []


def test_memory_read_models_list_napse_artifacts(tmp_path):
    packs = tmp_path / ".napse/context/context-packs"
    packs.mkdir(parents=True)
    (packs / "m1.json").write_text(
        json.dumps({"mission_id": "m1", "objective": "wire memory"}), encoding="utf-8"
    )
    episodes = tmp_path / ".napse/memory/episodes"
    episodes.mkdir(parents=True)
    (episodes / "m1.json").write_text(json.dumps({"agent_called": "codex"}), encoding="utf-8")
    validation = tmp_path / ".napse/memory/validation"
    validation.mkdir(parents=True)
    (validation / "m1.json").write_text(json.dumps({"deleted_ids": ["x"]}), encoding="utf-8")

    app = create_app()
    app.dependency_overrides[get_napse_root] = lambda: tmp_path
    client = TestClient(app)

    packs_body = client.get("/v1/memory/context-packs").json()
    episodes_body = client.get("/v1/memory/episodes").json()
    reports_body = client.get("/v1/memory/validation-reports").json()

    assert packs_body["context_packs"][0]["mission_id"] == "m1"
    assert episodes_body["episodes"][0]["agent_called"] == "codex"
    assert reports_body["validation_reports"][0]["deleted_ids"] == ["x"]
