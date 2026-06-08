"""Connector registry package for NAF SDK tool surfaces.

Responsibility: expose generic connector definitions consumed by API, MCP and
CLI without implementing concrete third-party adapters in the bootstrap slice.
"""

from naf_connectors.memory import (
    MemoryComponents,
    build_graph_memory,
    build_memory_components,
    build_session_cache,
    build_vector_store,
)
from naf_connectors.registry import (
    ConnectorDefinition,
    ConnectorRegistry,
    default_connector_registry,
)

__all__ = [
    "ConnectorDefinition",
    "ConnectorRegistry",
    "MemoryComponents",
    "build_graph_memory",
    "build_memory_components",
    "build_session_cache",
    "build_vector_store",
    "default_connector_registry",
]
