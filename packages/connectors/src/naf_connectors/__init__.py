"""Connector registry package for NAF SDK tool surfaces.

Responsibility: expose generic connector definitions consumed by API, MCP and
CLI without implementing concrete third-party adapters in the bootstrap slice.
"""

from naf_connectors.registry import (
    ConnectorDefinition,
    ConnectorRegistry,
    default_connector_registry,
)

__all__ = ["ConnectorDefinition", "ConnectorRegistry", "default_connector_registry"]
