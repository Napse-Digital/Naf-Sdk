"""Contract-first API routes for framework status, memory and connectors.

Responsibility: expose shared core state through FastAPI without embedding
agent orchestration or connector-specific business logic in the API layer.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from naf_connectors import default_connector_registry
from naf_sdk.contracts import ChatThreadStatus, EventType, WorkflowPattern
from naf_sdk.control_plane import (
    get_control_plane_chat_thread,
    list_control_plane_agenda_events,
    list_control_plane_agents,
    list_control_plane_chat_threads,
    list_control_plane_chat_turns,
    list_control_plane_eval_manifests,
    list_control_plane_events,
    list_control_plane_workflows,
)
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


@router.get("/workflows", operation_id="list_workflows")
async def list_workflows() -> dict[str, object]:
    """List workflow definitions; topology is derived from each pattern."""

    return {
        "workflows": [
            workflow.model_dump(mode="json") for workflow in list_control_plane_workflows()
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


# Endpoint read-only para a página Agentes consumir AgentSpec sem acionar runtime.
@router.get("/agents", operation_id="list_agents")
async def list_agents() -> dict[str, object]:
    """List control-plane agent contracts without activation side effects."""

    return {"agents": [agent.model_dump(mode="json") for agent in list_control_plane_agents()]}


# Endpoint read-only para gates de eval usados por CLI/frontend/MCP.
@router.get("/evals/manifests", operation_id="list_eval_manifests")
async def list_eval_manifests() -> dict[str, object]:
    """List eval manifests used by agent activation gates."""

    return {
        "eval_manifests": [
            manifest.model_dump(mode="json") for manifest in list_control_plane_eval_manifests()
        ]
    }


# Endpoint read-only para a página Agenda consumir eventos sem scheduler real.
@router.get("/agenda/events", operation_id="list_agenda_events")
async def list_agenda_events() -> dict[str, object]:
    """List scheduled control-plane events for calendar views."""

    return {
        "events": [event.model_dump(mode="json") for event in list_control_plane_agenda_events()]
    }


# Endpoint read-only de auditoria/log operacional para CLI, MCP e futura /logs.
@router.get("/events", operation_id="list_events")
async def list_events(
    event_type: EventType | None = None,
    subject_id: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> dict[str, object]:
    """List canonical Event records from the F0 control-plane catalog."""

    return {
        "events": [
            event.model_dump(mode="json")
            for event in list_control_plane_events(
                event_type=event_type,
                subject_id=subject_id,
                limit=limit,
            )
        ]
    }


# Endpoints read-only para o chat do control plane, sem streaming ou LLM real.
@router.get("/chat/threads", operation_id="list_chat_threads")
async def list_chat_threads(
    agent_id: str | None = None,
    status: ChatThreadStatus | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> dict[str, object]:
    """List chat threads from the deterministic F0 read model."""

    return {
        "threads": [
            thread.model_dump(mode="json")
            for thread in list_control_plane_chat_threads(
                agent_id=agent_id,
                status=status,
                limit=limit,
            )
        ]
    }


@router.get("/chat/threads/{thread_id}", operation_id="get_chat_thread")
async def get_chat_thread(thread_id: str) -> dict[str, object]:
    """Return a chat thread with its messages and turns."""

    detail = get_control_plane_chat_thread(thread_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="chat_thread_not_found")

    thread, messages, turns = detail
    return {
        "thread": thread.model_dump(mode="json"),
        "messages": [message.model_dump(mode="json") for message in messages],
        "turns": [turn.model_dump(mode="json") for turn in turns],
    }


@router.get("/chat/threads/{thread_id}/turns", operation_id="list_chat_turns")
async def list_chat_turns(
    thread_id: str,
    limit: int = Query(default=50, ge=1, le=200),
) -> dict[str, object]:
    """List observable chat turns for a single thread."""

    return {
        "turns": [
            turn.model_dump(mode="json")
            for turn in list_control_plane_chat_turns(thread_id=thread_id, limit=limit)
        ]
    }


API_OPERATION_IDS = (
    "get_framework_status",
    "list_memory_backends",
    "search_memory",
    "list_memory_context_packs",
    "list_memory_episodes",
    "list_memory_validation_reports",
    "list_workflows",
    "list_workflow_patterns",
    "list_tool_connectors",
    "list_agents",
    "list_eval_manifests",
    "list_agenda_events",
    "list_events",
    "list_chat_threads",
    "get_chat_thread",
    "list_chat_turns",
)
