"""Redis-backed SessionCache adapter for short-lived state and locks.

Implements the ``naf_sdk.memory.services.SessionCache`` protocol with TTL on
values and a distributed lock (SET NX PX + owner-checked release). The Redis
client is injectable so unit tests can run without a live server; the in-memory
``InMemorySessionCache`` remains the deterministic fallback.
"""

from __future__ import annotations

import json
from typing import Protocol, cast

import redis


class RedisClientLike(Protocol):
    """Subset of the redis-py client surface used by the adapter."""

    def set(
        self,
        name: str,
        value: str,
        ex: int | None = ...,
        px: int | None = ...,
        nx: bool = ...,
    ) -> bool | None: ...

    def get(self, name: str) -> str | None: ...

    def delete(self, *names: str) -> int: ...


class RedisSessionCache:
    """Distributed session cache and lock surface backed by Redis."""

    def __init__(
        self,
        client: RedisClientLike,
        *,
        namespace: str = "naf",
        lock_ttl_ms: int = 30_000,
    ) -> None:
        self._client = client
        self._namespace = namespace
        self._lock_ttl_ms = lock_ttl_ms

    @classmethod
    def from_url(cls, url: str, **kwargs: object) -> RedisSessionCache:
        """Create an adapter from a redis:// URL using a decoded-response client."""

        client = cast(RedisClientLike, redis.Redis.from_url(url, decode_responses=True))
        return cls(client, **kwargs)  # type: ignore[arg-type]

    def _value_key(self, key: str) -> str:
        return f"{self._namespace}:session:{key}"

    def _lock_key(self, key: str) -> str:
        return f"{self._namespace}:lock:{key}"

    def set(self, key: str, value: object, ttl_seconds: int | None = None) -> None:
        self._client.set(self._value_key(key), json.dumps(value), ex=ttl_seconds)

    def get(self, key: str) -> object | None:
        raw = self._client.get(self._value_key(key))
        return None if raw is None else json.loads(raw)

    def delete(self, key: str) -> None:
        self._client.delete(self._value_key(key))

    def acquire_lock(self, key: str, owner: str) -> bool:
        lock_key = self._lock_key(key)
        if self._client.set(lock_key, owner, px=self._lock_ttl_ms, nx=True):
            return True
        return self._client.get(lock_key) == owner

    def release_lock(self, key: str, owner: str) -> bool:
        lock_key = self._lock_key(key)
        if self._client.get(lock_key) != owner:
            return False
        self._client.delete(lock_key)
        return True
