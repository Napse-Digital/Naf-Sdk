"""Behavior tests for the Qdrant vector memory adapter."""

import json

import pytest
from naf_connectors.qdrant import QdrantMemoryStore
from naf_sdk.contracts import MemoryItem, MemoryScope
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions

pytestmark = pytest.mark.unit


class FakeQdrantTransport:
    def __init__(self) -> None:
        self.requests: list[tuple[str, str, dict[str, object]]] = []

    def request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]:
        self.requests.append((method, path, payload))
        if path.endswith("/points/search"):
            return {
                "result": [
                    {
                        "payload": {
                            "item": {
                                "id": "mem_1",
                                "scope": "system",
                                "content": "Graphify",
                                "source": "test",
                            }
                        }
                    }
                ]
            }
        return {"result": "ok"}


class CreatingQdrantTransport:
    """Transport where the collection does not exist yet (GET raises)."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, str, dict[str, object]]] = []

    def request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]:
        self.requests.append((method, path, payload))
        if method == "GET":
            raise RuntimeError("404 collection not found")
        return {"result": True}


def test_qdrant_memory_store_upserts_and_searches_payloads():
    transport = FakeQdrantTransport()
    store = QdrantMemoryStore(
        url="http://qdrant.local",
        collection="naf_memory",
        transport=transport,
    )
    item = MemoryItem(id="mem_1", scope=MemoryScope.SYSTEM, content="Graphify", source="test")

    store.upsert([item], embeddings={"mem_1": (0.1, 0.2)})
    results = store.search(
        "graphify",
        filters=MemorySearchFilters(tenant_id="default"),
        options=MemorySearchOptions(limit=1),
        vector=(0.1, 0.2),
    )

    assert results[0].id == "mem_1"
    point = json.loads(json.dumps(transport.requests[0][2]))["points"][0]
    assert point["payload"]["item"]["id"] == "mem_1"
    assert point["id"] != "mem_1"  # Qdrant point id is a derived UUID


def test_ensure_collection_creates_with_vector_size_when_missing():
    transport = CreatingQdrantTransport()
    store = QdrantMemoryStore(
        url="http://qdrant.local", collection="mem", transport=transport, vector_size=8
    )

    store.ensure_collection()

    assert ("GET", "/collections/mem") in [(m, p) for m, p, _ in transport.requests]
    put = next(payload for method, _, payload in transport.requests if method == "PUT")
    assert put["vectors"] == {"size": 8, "distance": "Cosine"}


def test_upsert_auto_ensures_collection_only_once():
    transport = CreatingQdrantTransport()
    store = QdrantMemoryStore(
        url="http://qdrant.local", collection="mem", transport=transport, vector_size=4
    )
    item = MemoryItem(id="m1", scope=MemoryScope.SYSTEM, content="x", source="test")

    store.upsert([item], {"m1": (0.1, 0.2, 0.3, 0.4)})
    store.upsert([item], {"m1": (0.1, 0.2, 0.3, 0.4)})

    creates = [
        p for method, p, _ in transport.requests if method == "PUT" and p == "/collections/mem"
    ]
    assert len(creates) == 1
