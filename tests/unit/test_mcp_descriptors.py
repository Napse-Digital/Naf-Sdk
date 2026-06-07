"""Unit tests for dependency-free MCP descriptors.

Responsibility: verify the MCP package exposes server/tool metadata while the
actual MCP SDK binding remains deferred to an authorized slice.
"""

import pytest
from naf_mcp import (
    describe_server,
    list_mcp_tools,
)
from naf_mcp import (
    test_connector as run_connector_test,
)

pytestmark = pytest.mark.unit


def test_server_description_lists_surfaces_and_tools():
    description = describe_server()
    tools = description["tools"]

    assert description["name"] == "naf-mcp"
    assert description["surfaces"] == ["interna", "plataforma"]
    assert isinstance(tools, list)
    assert "napse_list_tool_connectors" in tools


def test_mcp_tools_include_connector_operation():
    tools = {tool.operation_id: tool for tool in list_mcp_tools()}

    assert tools["list_tool_connectors"].name == "napse_list_tool_connectors"
    assert tools["get_framework_status"].surface == "interna"
    assert tools["list_workflows"].name == "napse_list_workflows"
    assert tools["list_workflows"].surface == "plataforma"
    assert tools["list_agents"].name == "napse_list_agents"
    assert tools["list_eval_manifests"].surface == "interna"
    assert tools["list_agenda_events"].name == "napse_list_agenda_events"
    assert tools["list_events"].name == "napse_list_events"
    assert tools["list_events"].surface == "interna"
    assert tools["list_chat_threads"].name == "napse_list_chat_threads"
    assert tools["get_chat_thread"].name == "napse_get_chat_thread"
    assert tools["list_chat_turns"].name == "napse_list_chat_turns"


def test_mcp_connector_test_reports_unknown_connector():
    result = run_connector_test("missing")

    assert result == {"ok": False, "connector_id": "missing", "reason": "unknown_connector"}
