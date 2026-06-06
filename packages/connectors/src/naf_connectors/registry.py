"""Generic connector registry shared by API, MCP, CLI and frontend contracts.

Responsibility: describe available/planned connectors and their capabilities
without embedding tenant configuration, credentials, or concrete adapter code.
"""

from __future__ import annotations

from dataclasses import dataclass

from naf_sdk.contracts import ToolConnector, ToolConnectorStatus


@dataclass(frozen=True)
class ConnectorDefinition:
    """Framework-level connector metadata for control planes."""

    connector: ToolConnector
    category: str
    implementation_status: str
    surfaces: tuple[str, ...] = ("api", "mcp", "cli", "frontend")


class ConnectorRegistry:
    """Read-only connector catalog for the current bootstrap slice."""

    def __init__(self, definitions: tuple[ConnectorDefinition, ...]) -> None:
        self._definitions = {definition.connector.id: definition for definition in definitions}

    def list(self) -> tuple[ConnectorDefinition, ...]:
        return tuple(self._definitions.values())

    def get(self, connector_id: str) -> ConnectorDefinition | None:
        return self._definitions.get(connector_id)

    def test(self, connector_id: str) -> dict[str, object]:
        definition = self.get(connector_id)
        if definition is None:
            return {"ok": False, "connector_id": connector_id, "reason": "unknown_connector"}
        if definition.implementation_status != "implemented":
            return {
                "ok": False,
                "connector_id": connector_id,
                "reason": "adapter_not_implemented",
                "status": definition.implementation_status,
            }
        return {"ok": True, "connector_id": connector_id, "reason": "ready"}


def default_connector_registry() -> ConnectorRegistry:
    """Return the contract-first catalog shown by control planes."""

    definitions = (
        ConnectorDefinition(
            connector=ToolConnector(
                id="whatsapp-business",
                name="WhatsApp Business",
                status=ToolConnectorStatus.AVAILABLE,
                capabilities=("messages.receive", "messages.send", "webhooks"),
            ),
            category="communication",
            implementation_status="planned_adapter",
        ),
        ConnectorDefinition(
            connector=ToolConnector(
                id="slack",
                name="Slack",
                status=ToolConnectorStatus.AVAILABLE,
                capabilities=("messages.send", "events.receive"),
            ),
            category="communication",
            implementation_status="planned_adapter",
        ),
        ConnectorDefinition(
            connector=ToolConnector(
                id="notion",
                name="Notion",
                status=ToolConnectorStatus.AVAILABLE,
                capabilities=("pages.read", "pages.write", "databases.query"),
            ),
            category="productivity",
            implementation_status="planned_adapter",
        ),
        ConnectorDefinition(
            connector=ToolConnector(
                id="postgresql",
                name="PostgreSQL",
                status=ToolConnectorStatus.AVAILABLE,
                capabilities=("query.read", "query.write"),
            ),
            category="data",
            implementation_status="planned_adapter",
        ),
    )
    return ConnectorRegistry(definitions)
