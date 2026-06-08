"""Neo4j-backed GraphMemoryAdapter for relationship context and GraphRAG.

Implements the ``naf_sdk.memory.services.GraphMemoryAdapter`` protocol with
MERGE-based upserts and bounded traversal. The driver is injectable so unit
tests can run without a live server; the in-memory ``InMemoryGraphMemoryAdapter``
(and Graphify) remain the fallback until Neo4j is provisioned.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Protocol, cast

from neo4j import GraphDatabase

_LINK_CYPHER = (
    "MERGE (s:MemoryItem {id: $source_id}) "
    "MERGE (t:MemoryItem {id: $target_id}) "
    "MERGE (s)-[r:REL {relation: $relation}]->(t)"
)

_NEIGHBORS_CYPHER = (
    "MATCH (s:MemoryItem {id: $item_id})-[r:REL]->(t:MemoryItem) "
    "WHERE $relation IS NULL OR r.relation = $relation "
    "RETURN t.id AS id LIMIT $limit"
)


class Neo4jSessionLike(Protocol):
    """Subset of the neo4j Session surface used by the adapter."""

    def __enter__(self) -> Neo4jSessionLike: ...

    def __exit__(self, *exc: object) -> bool | None: ...

    def run(self, query: str, **params: object) -> Iterable[Mapping[str, object]]: ...


class Neo4jDriverLike(Protocol):
    """Subset of the neo4j Driver surface used by the adapter."""

    def session(self, database: str | None = ...) -> Neo4jSessionLike: ...


class Neo4jGraphMemoryAdapter:
    """Relationship memory adapter backed by Neo4j."""

    def __init__(
        self,
        driver: Neo4jDriverLike,
        *,
        database: str | None = None,
        max_neighbors: int = 100,
    ) -> None:
        self._driver = driver
        self._database = database
        self._max_neighbors = max_neighbors

    @classmethod
    def from_url(
        cls,
        url: str,
        *,
        auth: tuple[str, str] | None = None,
        database: str | None = None,
        max_neighbors: int = 100,
    ) -> Neo4jGraphMemoryAdapter:
        """Create an adapter from a bolt:// URL with an optional basic auth pair."""

        driver = cast(Neo4jDriverLike, GraphDatabase.driver(url, auth=auth))
        return cls(driver, database=database, max_neighbors=max_neighbors)

    def link(self, source_id: str, relation: str, target_id: str) -> None:
        with self._driver.session(database=self._database) as session:
            session.run(
                _LINK_CYPHER,
                source_id=source_id,
                target_id=target_id,
                relation=relation,
            )

    def neighbors(self, item_id: str, relation: str | None = None) -> tuple[str, ...]:
        with self._driver.session(database=self._database) as session:
            result = session.run(
                _NEIGHBORS_CYPHER,
                item_id=item_id,
                relation=relation,
                limit=self._max_neighbors,
            )
            return tuple(str(record["id"]) for record in result)
