"""Memory layer exports for the internal NAF SDK core.

Responsibility: expose datastore-agnostic memory service contracts so API, CLI,
MCP and agents can share the same memory semantics before concrete adapters are
authorized and implemented.
"""

from naf_sdk.memory.embeddings import (
    DeterministicEmbeddingProvider,
    EmbeddingProvider,
    HttpEmbeddingProvider,
    build_embedding_provider,
)
from naf_sdk.memory.factory import (
    MemorySettings,
    build_memory_store,
    seed_memory_items,
)
from naf_sdk.memory.search import (
    RetrievalBindingUnavailableError,
    RetrievalReranker,
    RetrievalRuntimeResolver,
    ResolvedRetrievalBindings,
    SemanticMemorySearch,
    hybrid_search,
    resolve_retrieval_bindings,
)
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
from naf_sdk.memory.store import (
    InMemoryMemoryStore,
    MemoryManifest,
    MemorySearchFilters,
    MemorySearchOptions,
    MemoryStore,
    MemoryValidationReport,
    PostgresMemoryStore,
    validate_active_memory_cache,
)

__all__ = [
    "DeterministicEmbeddingProvider",
    "EmbeddingProvider",
    "HttpEmbeddingProvider",
    "InMemoryGraphMemoryAdapter",
    "InMemoryMemoryRepository",
    "InMemoryMemoryStore",
    "InMemorySessionCache",
    "InMemoryVectorMemoryAdapter",
    "MemoryBackend",
    "MemoryManifest",
    "MemoryQuery",
    "MemoryRepository",
    "MemorySearchFilters",
    "MemorySearchOptions",
    "MemoryService",
    "MemorySettings",
    "MemoryStore",
    "MemoryValidationReport",
    "PostgresMemoryStore",
    "RetrievalBindingUnavailableError",
    "RetrievalReranker",
    "RetrievalRuntimeResolver",
    "ResolvedRetrievalBindings",
    "SemanticMemorySearch",
    "SessionCache",
    "VectorMemoryAdapter",
    "build_embedding_provider",
    "build_memory_store",
    "create_default_memory_service",
    "hybrid_search",
    "planned_memory_backends",
    "resolve_retrieval_bindings",
    "seed_memory_items",
    "validate_active_memory_cache",
]
