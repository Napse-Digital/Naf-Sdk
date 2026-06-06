"""Bootstrap MCP server description.

Responsibility: provide a dependency-free server descriptor until the actual
MCP SDK binding is authorized for the implementation phase.
"""

from __future__ import annotations

from naf_mcp.tools import list_mcp_tools


def describe_server() -> dict[str, object]:
    """Return the configured MCP surfaces and tool names."""

    tools = list_mcp_tools()
    return {
        "name": "naf-mcp",
        "surfaces": sorted({tool.surface for tool in tools}),
        "tools": [tool.name for tool in tools],
    }
