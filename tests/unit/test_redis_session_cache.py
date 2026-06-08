"""Behavior tests for the Redis session cache adapter using a fake client."""

import pytest
from naf_connectors.redis import RedisSessionCache

pytestmark = pytest.mark.unit


class FakeRedis:
    """Minimal in-memory stand-in for the redis-py client surface."""

    def __init__(self) -> None:
        self.store: dict[str, str] = {}

    def set(
        self,
        name: str,
        value: str,
        ex: int | None = None,
        px: int | None = None,
        nx: bool = False,
    ) -> bool | None:
        if nx and name in self.store:
            return None
        self.store[name] = value
        return True

    def get(self, name: str) -> str | None:
        return self.store.get(name)

    def delete(self, *names: str) -> int:
        removed = 0
        for name in names:
            if self.store.pop(name, None) is not None:
                removed += 1
        return removed


def test_set_get_delete_roundtrip_json_values():
    cache = RedisSessionCache(FakeRedis())

    cache.set("session", {"turn": 1})
    assert cache.get("session") == {"turn": 1}

    cache.delete("session")
    assert cache.get("session") is None


def test_get_missing_key_returns_none():
    assert RedisSessionCache(FakeRedis()).get("missing") is None


def test_acquire_lock_is_exclusive_and_reentrant_for_owner():
    cache = RedisSessionCache(FakeRedis())

    assert cache.acquire_lock("task", "claude") is True
    assert cache.acquire_lock("task", "codex") is False
    assert cache.acquire_lock("task", "claude") is True


def test_release_lock_only_by_owner_then_reacquire():
    cache = RedisSessionCache(FakeRedis())
    cache.acquire_lock("task", "claude")

    assert cache.release_lock("task", "codex") is False
    assert cache.release_lock("task", "claude") is True
    assert cache.acquire_lock("task", "codex") is True


def test_namespacing_separates_value_and_lock_keys():
    fake = FakeRedis()
    cache = RedisSessionCache(fake, namespace="proj")

    cache.set("k", "v")
    cache.acquire_lock("k", "owner")

    assert "proj:session:k" in fake.store
    assert "proj:lock:k" in fake.store
