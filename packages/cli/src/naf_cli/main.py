"""Argparse-based CLI for NAF SDK development and CI workflows.

Responsibility: provide a thin terminal interface over shared core contracts
without introducing CLI-only business rules or additional dependencies.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from naf_connectors import default_connector_registry
from naf_sdk.contracts import ChatThreadStatus, EventType, WorkflowPattern
from naf_sdk.control_plane import (
    get_control_plane_chat_thread,
    list_control_plane_agenda_events,
    list_control_plane_agents,
    list_control_plane_chat_threads,
    list_control_plane_eval_manifests,
    list_control_plane_events,
    list_control_plane_workflows,
)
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


def _list_workflows(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    for workflow in list_control_plane_workflows():
        print(
            f"{workflow.id}: {workflow.name} "
            f"pattern={workflow.pattern.value} steps={len(workflow.steps)}"
        )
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


# Exibe agentes do catálogo core com o estado de eval que bloqueia ativação.
def _list_agents(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    manifests = {manifest.id: manifest for manifest in list_control_plane_eval_manifests()}
    for agent in list_control_plane_agents():
        manifest = manifests.get(agent.eval_manifest_id or "")
        eval_status = manifest.status.value if manifest else "missing_manifest"
        print(f"{agent.id}: {agent.name} [{agent.status.value}] eval={eval_status}")
    return 0


# Exibe manifestos de eval canônicos para auditoria local via terminal.
def _list_eval_manifests(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    for manifest in list_control_plane_eval_manifests():
        print(f"{manifest.id}: agent={manifest.agent_id} status={manifest.status.value}")
    return 0


# Exibe eventos de agenda planejados sem implementar scheduler na CLI.
def _list_agenda(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    for event in list_control_plane_agenda_events():
        print(f"{event.id}: {event.title} [{event.status.value}] {event.starts_at.isoformat()}")
    return 0


# Exibe eventos canônicos de auditoria/log com os mesmos filtros de REST/MCP.
def _list_events(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    event_type = EventType(args.event_type) if args.event_type else None
    for event in list_control_plane_events(
        event_type=event_type,
        subject_id=args.subject_id,
        limit=args.limit,
    ):
        print(
            f"{event.id}: {event.event_type.value} subject={event.subject_id} "
            f"{event.created_at.isoformat()} - {event.message}"
        )
    return 0


# Exibe threads de chat canônicas sem executar LLM, streaming ou runtime real.
def _list_chat_threads(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    status = ChatThreadStatus(args.status) if args.status else None
    for thread in list_control_plane_chat_threads(
        agent_id=args.agent_id,
        status=status,
        limit=args.limit,
    ):
        print(f"{thread.id}: {thread.title} [{thread.status.value}] agent={thread.agent_id}")
    return 0


# Exibe detalhe de uma thread com mensagens e turns para inspeção local.
def _show_chat_thread(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    detail = get_control_plane_chat_thread(args.thread_id)
    if detail is None:
        print(f"chat thread not found: {args.thread_id}")
        return 2

    thread, messages, turns = detail
    print(f"{thread.id}: {thread.title} [{thread.status.value}]")
    for message in messages:
        print(f"{message.id} [{message.role.value}] {message.content}")
    for turn in turns:
        print(f"{turn.id}: {turn.status.value}")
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


def _add_chat_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Register chat inspection commands on the root parser."""

    chat = subparsers.add_parser("chat", help="Inspect chat contracts")
    chat_subparsers = chat.add_subparsers(dest="chat_command", required=True)
    chat_threads = chat_subparsers.add_parser("threads", help="List chat threads")
    chat_threads.add_argument("--agent-id")
    chat_threads.add_argument("--status", choices=[status.value for status in ChatThreadStatus])
    chat_threads.add_argument("--limit", type=int, default=50)
    chat_threads.set_defaults(handler=_list_chat_threads)
    chat_show = chat_subparsers.add_parser("show", help="Show a chat thread")
    chat_show.add_argument("thread_id")
    chat_show.set_defaults(handler=_show_chat_thread)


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

    workflows = subparsers.add_parser("workflows", help="Inspect workflow definitions")
    workflows_subparsers = workflows.add_subparsers(dest="workflows_command", required=True)
    workflows_list = workflows_subparsers.add_parser("list", help="List workflow definitions")
    workflows_list.set_defaults(handler=_list_workflows)

    agents = subparsers.add_parser("agents", help="Inspect agent contracts")
    agents_subparsers = agents.add_subparsers(dest="agents_command", required=True)
    agents_list = agents_subparsers.add_parser("list", help="List control-plane agents")
    agents_list.set_defaults(handler=_list_agents)

    evals = subparsers.add_parser("eval", help="Inspect eval contracts")
    eval_subparsers = evals.add_subparsers(dest="eval_command", required=True)
    eval_list = eval_subparsers.add_parser("list", help="List eval manifests")
    eval_list.set_defaults(handler=_list_eval_manifests)
    eval_run = eval_subparsers.add_parser("run", help="Reserved eval run command")
    eval_run.set_defaults(handler=_not_implemented)

    agenda = subparsers.add_parser("agenda", help="Inspect agenda contracts")
    agenda_subparsers = agenda.add_subparsers(dest="agenda_command", required=True)
    agenda_list = agenda_subparsers.add_parser("list", help="List scheduled agenda events")
    agenda_list.set_defaults(handler=_list_agenda)

    events = subparsers.add_parser("events", help="Inspect audit/event contracts")
    events_subparsers = events.add_subparsers(dest="events_command", required=True)
    events_list = events_subparsers.add_parser("list", help="List audit and operational events")
    events_list.add_argument(
        "--type", dest="event_type", choices=[kind.value for kind in EventType]
    )
    events_list.add_argument("--subject-id")
    events_list.add_argument("--limit", type=int, default=50)
    events_list.set_defaults(handler=_list_events)

    _add_chat_parser(subparsers)

    tools = subparsers.add_parser("tools", help="Inspect connector/tool contracts")
    tools_subparsers = tools.add_subparsers(dest="tools_command", required=True)
    tools_list = tools_subparsers.add_parser("list", help="List connector catalog")
    tools_list.set_defaults(handler=_list_tools)
    tools_test = tools_subparsers.add_parser("test", help="Test a connector adapter")
    tools_test.add_argument("connector_id")
    tools_test.set_defaults(handler=_test_tool)

    gates = subparsers.add_parser("gates", help="List required local/CI gates")
    gates.set_defaults(handler=_print_gates)

    for reserved in ("init", "run"):
        command = subparsers.add_parser(reserved, help=f"Reserved {reserved} command")
        command.set_defaults(handler=_not_implemented)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""

    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
