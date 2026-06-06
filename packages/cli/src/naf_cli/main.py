"""Argparse-based CLI for NAF SDK development and CI workflows.

Responsibility: provide a thin terminal interface over shared core contracts
without introducing CLI-only business rules or additional dependencies.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from naf_connectors import default_connector_registry
from naf_sdk.contracts import WorkflowPattern
from naf_sdk.memory import planned_memory_backends

NAPSE_BANNER = """@@@@@@@@@@@@@@@@
@@@  NAPSE  @@@
@@@@@@@@@@@@@@@@"""


def _print_status(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    print("NAF SDK internal status: F0 backend/CLI/MCP/memory foundation")
    print("Rule: NOF especifica · AgentCortex decide · Runtime executa")
    return 0


def _print_memory(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    for backend in planned_memory_backends():
        responsibilities = ", ".join(backend.responsibilities)
        print(f"{backend.id}: {backend.engine} [{backend.role}] -> {responsibilities}")
    return 0


def _print_flows(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    for pattern in WorkflowPattern:
        print(pattern.value)
    return 0


def _print_gates(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    gates = (
        "branch-not-main",
        "repository-map-updated",
        "ruff-format",
        "ruff-check",
        "pyright",
        "pytest-unit",
        "pytest-contract",
        "evals-before-agent-activation",
    )
    for gate in gates:
        print(gate)
    return 0


def _list_tools(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    registry = default_connector_registry()
    for definition in registry.list():
        connector = definition.connector
        print(
            f"{connector.id}: {connector.name} "
            f"[{definition.category}/{definition.implementation_status}]"
        )
    return 0


def _test_tool(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    result = default_connector_registry().test(args.connector_id)
    print(result)
    return 0 if result["ok"] else 2


def _not_implemented(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    print(f"`naf {args.command}` is contract-reserved and not executable in F0.")
    return 2


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser without importing runtime-only infrastructure."""

    parser = argparse.ArgumentParser(prog="naf", description="NAF SDK developer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    status = subparsers.add_parser("status", help="Show framework status")
    status.set_defaults(handler=_print_status)

    memory = subparsers.add_parser("memory", help="Inspect memory contracts")
    memory_subparsers = memory.add_subparsers(dest="memory_command", required=True)
    inspect_memory = memory_subparsers.add_parser("inspect", help="List planned memory stores")
    inspect_memory.set_defaults(handler=_print_memory)

    flow = subparsers.add_parser("flow", help="Inspect workflow contracts")
    flow_subparsers = flow.add_subparsers(dest="flow_command", required=True)
    visualize = flow_subparsers.add_parser("visualize", help="List supported workflow patterns")
    visualize.set_defaults(handler=_print_flows)

    tools = subparsers.add_parser("tools", help="Inspect connector/tool contracts")
    tools_subparsers = tools.add_subparsers(dest="tools_command", required=True)
    tools_list = tools_subparsers.add_parser("list", help="List connector catalog")
    tools_list.set_defaults(handler=_list_tools)
    tools_test = tools_subparsers.add_parser("test", help="Test a connector adapter")
    tools_test.add_argument("connector_id")
    tools_test.set_defaults(handler=_test_tool)

    gates = subparsers.add_parser("gates", help="List required local/CI gates")
    gates.set_defaults(handler=_print_gates)

    for reserved in ("init", "run", "eval"):
        command = subparsers.add_parser(reserved, help=f"Reserved {reserved} command")
        command.set_defaults(handler=_not_implemented)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""

    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
