"""Behavior tests for the Neo4j graph-memory adapter using a fake driver."""

from collections.abc import Mapping

import pytest
from naf_connectors.neo4j import Neo4jGraphMemoryAdapter

pytestmark = pytest.mark.unit


class FakeSession:
    def __init__(self, driver: "FakeDriver") -> None:
        self._driver = driver

    def __enter__(self) -> "FakeSession":
        return self

    def __exit__(self, *exc: object) -> bool:
        return False

    def run(self, query: str, **params: object) -> list[Mapping[str, object]]:
        self._driver.calls.append((query, params))
        return list(self._driver.results)


class FakeDriver:
    def __init__(self, results: list[Mapping[str, object]] | None = None) -> None:
        self.calls: list[tuple[str, dict[str, object]]] = []
        self.results: list[Mapping[str, object]] = results or []
        self.database: str | None = None

    def session(self, database: str | None = None) -> FakeSession:
        self.database = database
        return FakeSession(self)


def test_link_issues_merge_cypher_with_params():
    driver = FakeDriver()
    adapter = Neo4jGraphMemoryAdapter(driver)

    adapter.link("a", "depends_on", "b")

    query, params = driver.calls[0]
    assert "MERGE" in query
    assert params == {"source_id": "a", "target_id": "b", "relation": "depends_on"}


def test_neighbors_parses_id_records_and_applies_limit():
    driver = FakeDriver(results=[{"id": "b"}, {"id": "c"}])
    adapter = Neo4jGraphMemoryAdapter(driver, max_neighbors=5)

    neighbors = adapter.neighbors("a", relation="depends_on")

    assert neighbors == ("b", "c")
    _, params = driver.calls[0]
    assert params == {"item_id": "a", "relation": "depends_on", "limit": 5}


def test_neighbors_without_relation_passes_none():
    driver = FakeDriver(results=[])
    adapter = Neo4jGraphMemoryAdapter(driver)

    assert adapter.neighbors("a") == ()
    _, params = driver.calls[0]
    assert params["relation"] is None
