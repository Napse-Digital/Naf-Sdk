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
    assert json.loads(json.dumps(transport.requests[0][2]))["points"][0]["id"] == "mem_1"
