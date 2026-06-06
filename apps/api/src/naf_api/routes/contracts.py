"""Contract-first API routes for framework status, memory and connectors.

Responsibility: expose shared core state through FastAPI without embedding
agent orchestration or connector-specific business logic in the API layer.
"""

from __future__ import annotations

from fastapi import APIRouter
from naf_connectors import default_connector_registry
from naf_sdk.contracts import WorkflowPattern
from naf_sdk.memory import planned_memory_backends

router = APIRouter(prefix="/v1", tags=["contracts"])


@router.get("/status", operation_id="get_framework_status")
async def get_framework_status() -> dict[str, object]:
    """Return current framework foundation status for control planes."""

    return {
        "phase": "F0",
        "slice": "backend-cli-mcp-ci-memory",
        "rule": "NOF especifica · AgentCortex decide · Runtime executa",
        "frontend_branding": "Napse",
        "internal_name": "NAF SDK",
    }


@router.get("/memory/backends", operation_id="list_memory_backends")
async def list_memory_backends() -> dict[str, object]:
    """List the planned four-store memory split."""

    return {
        "backends": [
            {
                "id": backend.id,
                "engine": backend.engine,
                "role": backend.role,
                "responsibilities": list(backend.responsibilities),
            }
            for backend in planned_memory_backends()
        ]
    }


@router.get("/workflows/patterns", operation_id="list_workflow_patterns")
async def list_workflow_patterns() -> dict[str, object]:
    """List workflow patterns implemented by the LangGraph runtime."""

    return {"patterns": [pattern.value for pattern in WorkflowPattern]}


@router.get("/connectors", operation_id="list_tool_connectors")
async def list_tool_connectors() -> dict[str, object]:
    """List connector definitions without tenant credentials/configuration."""

    registry = default_connector_registry()
    return {
        "connectors": [
            {
                "id": definition.connector.id,
                "name": definition.connector.name,
                "status": definition.connector.status.value,
                "category": definition.category,
                "implementation_status": definition.implementation_status,
                "capabilities": list(definition.connector.capabilities),
                "surfaces": list(definition.surfaces),
            }
            for definition in registry.list()
        ]
    }


API_OPERATION_IDS = (
    "get_framework_status",
    "list_memory_backends",
    "list_workflow_patterns",
    "list_tool_connectors",
)
