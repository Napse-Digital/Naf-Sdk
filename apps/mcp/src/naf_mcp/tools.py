"""MCP tool descriptors derived from canonical API operation IDs.

Responsibility: define the bootstrap MCP surface without adding an MCP SDK
dependency yet, while keeping every tool aligned to REST contract names.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from naf_api.routes.contracts import API_OPERATION_IDS
from naf_connectors import default_connector_registry


@dataclass(frozen=True)
class McpToolDescriptor:
    """Static MCP descriptor used by contract tests and future server binding."""

    name: str
    operation_id: str
    surface: str
    description: str
    input_schema: dict[str, object] = field(default_factory=dict)


def list_mcp_tools() -> tuple[McpToolDescriptor, ...]:
    """Return MCP descriptors mapped one-to-one to API operation IDs."""

    return (
        McpToolDescriptor(
            name="napse_get_framework_status",
            operation_id="get_framework_status",
            surface="interna",
            description="Read framework status, phase and internal control-plane state.",
        ),
        McpToolDescriptor(
            name="napse_list_memory_backends",
            operation_id="list_memory_backends",
            surface="plataforma",
            description="List the planned Postgres/Redis/Qdrant/Neo4j memory split.",
        ),
        McpToolDescriptor(
            name="napse_search_memory",
            operation_id="search_memory",
            surface="plataforma",
            description="Search active NAF Memory (Postgres source of truth) by text and filters.",
            input_schema={
                "type": "object",
                "properties": {
                    "q": {"type": "string"},
                    "tenant_id": {"type": "string"},
                    "repo_id": {"type": "string"},
                    "kind": {"type": "string"},
                    "agent_scope": {"type": "string"},
                    "status": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                },
            },
        ),
        McpToolDescriptor(
            name="napse_list_memory_context_packs",
            operation_id="list_memory_context_packs",
            surface="interna",
            description="List governed context packs emitted by the coding-agent runtime.",
        ),
        McpToolDescriptor(
            name="napse_list_memory_episodes",
            operation_id="list_memory_episodes",
            surface="interna",
            description="List summarized memory episodes from completed coordinator runs.",
        ),
        McpToolDescriptor(
            name="napse_list_memory_validation_reports",
            operation_id="list_memory_validation_reports",
            surface="interna",
            description="List validation reports of removed completed missions/tasks.",
        ),
        McpToolDescriptor(
            name="napse_list_workflows",
            operation_id="list_workflows",
            surface="plataforma",
            description="List pattern-driven workflow definitions for control planes.",
        ),
        McpToolDescriptor(
            name="napse_list_workflow_patterns",
            operation_id="list_workflow_patterns",
            surface="plataforma",
            description="List LangGraph workflow patterns supported by the runtime.",
        ),
        McpToolDescriptor(
            name="napse_list_tool_connectors",
            operation_id="list_tool_connectors",
            surface="plataforma",
            description="List generic connector catalog and capabilities.",
        ),
        McpToolDescriptor(
            name="napse_list_agents",
            operation_id="list_agents",
            surface="plataforma",
            description="List agent contracts for control-plane views.",
        ),
        McpToolDescriptor(
            name="napse_list_eval_manifests",
            operation_id="list_eval_manifests",
            surface="interna",
            description="List eval manifests that gate agent activation.",
        ),
        McpToolDescriptor(
            name="napse_list_agenda_events",
            operation_id="list_agenda_events",
            surface="plataforma",
            description="List scheduled agenda events for calendar views.",
        ),
        McpToolDescriptor(
            name="napse_list_events",
            operation_id="list_events",
            surface="interna",
            description="List audit and operational events for logs and history views.",
            input_schema={
                "type": "object",
                "properties": {
                    "event_type": {"type": "string"},
                    "subject_id": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                },
            },
        ),
        McpToolDescriptor(
            name="napse_list_chat_threads",
            operation_id="list_chat_threads",
            surface="plataforma",
            description="List chat threads for control-plane conversation views.",
            input_schema={
                "type": "object",
                "properties": {
                    "agent_id": {"type": "string"},
                    "status": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                },
            },
        ),
        McpToolDescriptor(
            name="napse_get_chat_thread",
            operation_id="get_chat_thread",
            surface="plataforma",
            description="Read a chat thread with canonical messages and turns.",
            input_schema={
                "type": "object",
                "required": ["thread_id"],
                "properties": {"thread_id": {"type": "string"}},
            },
        ),
        McpToolDescriptor(
            name="napse_list_chat_turns",
            operation_id="list_chat_turns",
            surface="plataforma",
            description="List observable user-agent turns for a chat thread.",
            input_schema={
                "type": "object",
                "required": ["thread_id"],
                "properties": {
                    "thread_id": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                },
            },
        ),
    )


def validate_mcp_contract_alignment() -> bool:
    """Check that MCP descriptors derive from known API operation IDs."""

    operation_ids = {tool.operation_id for tool in list_mcp_tools()}
    return operation_ids == set(API_OPERATION_IDS)


def test_connector(connector_id: str) -> dict[str, object]:
    """Expose connector test semantics for future MCP server wiring."""

    return default_connector_registry().test(connector_id)
