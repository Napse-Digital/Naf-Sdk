"""Contract tests for shared API/MCP/CLI/frontend-facing schemas.

Responsibility: prevent public surfaces from defining parallel models or MCP
operation IDs that diverge from the canonical REST contract names.
"""

import naf_api
import naf_mcp
import pytest
from naf_api.routes.contracts import API_OPERATION_IDS
from naf_sdk import contracts
from naf_sdk.contracts import (
    AgendaEvent,
    AgentSpec,
    ChatThread,
    ChatTurn,
    EvalManifest,
    Event,
    MemoryItem,
    Message,
    ToolConnector,
    WorkflowDefinition,
    WorkflowRun,
)

pytestmark = pytest.mark.contract


def test_public_contracts_have_stable_schema_titles_for_surfaces():
    schemas = {
        model.__name__: model.model_json_schema()["title"]
        for model in (
            AgentSpec,
            AgendaEvent,
            ChatThread,
            ChatTurn,
            WorkflowDefinition,
            WorkflowRun,
            ToolConnector,
            MemoryItem,
            Message,
            Event,
            EvalManifest,
        )
    }

    assert schemas == {
        "AgentSpec": "AgentSpec",
        "AgendaEvent": "AgendaEvent",
        "ChatThread": "ChatThread",
        "ChatTurn": "ChatTurn",
        "WorkflowDefinition": "WorkflowDefinition",
        "WorkflowRun": "WorkflowRun",
        "ToolConnector": "ToolConnector",
        "MemoryItem": "MemoryItem",
        "Message": "Message",
        "Event": "Event",
        "EvalManifest": "EvalManifest",
    }


def test_surface_packages_import_without_defining_parallel_contracts():
    assert naf_api.__version__ == "0.0.0"
    assert naf_mcp.__version__ == "0.0.0"
    assert contracts.AgentSpec is AgentSpec


def test_mcp_tools_match_api_operation_ids():
    assert naf_mcp.validate_mcp_contract_alignment() is True
    assert {tool.operation_id for tool in naf_mcp.list_mcp_tools()} == set(API_OPERATION_IDS)
