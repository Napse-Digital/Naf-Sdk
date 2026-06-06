"""naf-mcp — servidor MCP da Napse (superfícies plataforma + interna).

Responsibility: expose dependency-free MCP descriptors until the concrete MCP
SDK binding is authorized, always deriving tool names from API contracts.
"""

from naf_mcp.server import describe_server
from naf_mcp.tools import list_mcp_tools, test_connector, validate_mcp_contract_alignment

__version__ = "0.0.0"

__all__ = [
    "__version__",
    "describe_server",
    "list_mcp_tools",
    "test_connector",
    "validate_mcp_contract_alignment",
]
