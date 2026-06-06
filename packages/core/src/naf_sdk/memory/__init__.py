"""Memory layer exports for the internal NAF SDK core.

Responsibility: expose datastore-agnostic memory service contracts so API, CLI,
MCP and agents can share the same memory semantics before concrete adapters are
authorized and implemented.
"""

from naf_sdk.memory.services import (
    InMemoryGraphMemoryAdapter,
    InMemoryMemoryRepository,
    InMemorySessionCache,
    InMemoryVectorMemoryAdapter,
    MemoryBackend,
    MemoryQuery,
    MemoryRepository,
    MemoryService,
    SessionCache,
    VectorMemoryAdapter,
    create_default_memory_service,
    planned_memory_backends,
)

__all__ = [
    "InMemoryGraphMemoryAdapter",
    "InMemoryMemoryRepository",
    "InMemorySessionCache",
    "InMemoryVectorMemoryAdapter",
    "MemoryBackend",
    "MemoryQuery",
    "MemoryRepository",
    "MemoryService",
    "SessionCache",
    "VectorMemoryAdapter",
    "create_default_memory_service",
    "planned_memory_backends",
]
