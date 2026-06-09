"""Qdrant vector memory store implemented through the HTTP API."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from typing import Protocol
from urllib import request

from naf_sdk.contracts import MemoryItem
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions


def _point_id(item_id: str) -> str:
    """Map an arbitrary MemoryItem id to a Qdrant-valid UUID point id.

    Qdrant point ids must be uint64 or UUID; the canonical id is preserved in the
    point payload (``payload.item.id``), so retrieval still returns the real id.
    """

    return str(uuid.uuid5(uuid.NAMESPACE_URL, item_id))


class QdrantTransport(Protocol):
    def request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]: ...


@dataclass(frozen=True)
class QdrantHttpTransport:
    """Small stdlib transport for Qdrant's JSON HTTP API."""

    base_url: str
    api_key: str | None = None
    timeout: float = 10.0

    def request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]:
        body = json.dumps(payload).encode("utf-8") if payload else None
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["api-key"] = self.api_key
        req = request.Request(
            f"{self.base_url.rstrip('/')}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        with request.urlopen(req, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))


class QdrantMemoryStore:
    """Semantic retrieval adapter. Source-of-truth remains Postgres/MemoryStore."""

    def __init__(
        self,
        url: str,
        collection: str,
        api_key: str | None = None,
        transport: QdrantTransport | None = None,
        vector_size: int | None = None,
    ) -> None:
        self.url = url
        self.collection = collection
        self.transport = transport or QdrantHttpTransport(url, api_key=api_key)
        self.vector_size = vector_size
        self._ensured = False

    def ensure_collection(self, dimension: int | None = None, distance: str = "Cosine") -> None:
        """Create the collection with the embedding dimension if it does not exist."""

        size = dimension or self.vector_size
        if size is None:
            return
        try:
            self.transport.request("GET", f"/collections/{self.collection}", {})
        except Exception:
            self.transport.request(
                "PUT",
                f"/collections/{self.collection}",
                {"vectors": {"size": size, "distance": distance}},
            )
        self._ensured = True

    def upsert(
        self,
        items: tuple[MemoryItem, ...] | list[MemoryItem],
        embeddings: dict[str, tuple[float, ...]] | None = None,
    ) -> None:
        if not self._ensured and self.vector_size is not None:
            self.ensure_collection()
        embeddings = embeddings or {}
        points = []
        for item in items:
            vector = list(embeddings.get(item.id, ()))
            if not vector:
                vector = [0.0]
            points.append(
                {
                    "id": _point_id(item.id),
                    "vector": vector,
                    "payload": {"item": item.model_dump(mode="json")},
                }
            )
        self.transport.request(
            "PUT",
            f"/collections/{self.collection}/points",
            {"points": points, "wait": True},
        )

    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
        vector: tuple[float, ...] = (0.0,),
    ) -> tuple[MemoryItem, ...]:
        filters = filters or MemorySearchFilters()
        options = options or MemorySearchOptions()
        must = []
        for key, value in (
            ("tenant_id", filters.tenant_id),
            ("repo_id", filters.repo_id),
            ("kind", filters.kind.value if filters.kind else None),
            ("agent_scope", filters.agent_scope.value if filters.agent_scope else None),
            ("module", filters.module),
            ("source_path", filters.source_path),
            ("trust_level", filters.trust_level.value if filters.trust_level else None),
            ("status", filters.status.value if filters.status else None),
        ):
            if value is not None:
                must.append({"key": f"item.{key}", "match": {"value": value}})
        payload: dict[str, object] = {
            "vector": list(vector),
            "limit": options.limit,
            "with_payload": True,
        }
        if must:
            payload["filter"] = {"must": must}
        response = self.transport.request(
            "POST",
            f"/collections/{self.collection}/points/search",
            payload,
        )
        results = response.get("result", [])
        items = []
        for result in results if isinstance(results, list) else []:
            payload_item = (
                result.get("payload", {}).get("item") if isinstance(result, dict) else None
            )
            if isinstance(payload_item, dict):
                items.append(MemoryItem.model_validate(payload_item))
        return tuple(items)
