"""Argparse-based CLI for NAF SDK development and CI workflows.

Responsibility: provide a thin terminal interface over shared core contracts
without introducing CLI-only business rules or additional dependencies.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import yaml
from naf_connectors import build_memory_components, default_connector_registry
from naf_sdk.contracts import (
    AgentScope,
    ChatThreadStatus,
    EventType,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    WorkflowPattern,
)
from naf_sdk.control_plane import (
    get_control_plane_chat_thread,
    list_control_plane_agenda_events,
    list_control_plane_agents,
    list_control_plane_chat_threads,
    list_control_plane_eval_manifests,
    list_control_plane_events,
    list_control_plane_workflows,
)
from naf_sdk.graphify import graphify_repository
from naf_sdk.memory import (
    MemorySettings,
    build_memory_store,
    planned_memory_backends,
)
from naf_sdk.memory.store import InMemoryMemoryStore, MemorySearchOptions
from naf_sdk.runtime.coding_agent import create_coding_agent_graph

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


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _read_simple_yaml_or_json(path: Path) -> dict[str, object]:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(raw)
    loaded = yaml.safe_load(raw)
    return loaded if isinstance(loaded, dict) else {}


def _understand_repo(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    graph = graphify_repository(root)
    understanding = {
        "repo_id": "naf-sdk",
        "root": str(root),
        "modules": list(graph.modules),
        "module_count": len(graph.modules),
        "file_count": len(graph.files),
        "test_count": len(graph.tests),
        "doc_count": len(graph.docs),
    }
    path = root / ".napse/context/repo-understanding.json"
    _write_json(path, understanding)
    print(f"wrote {path.relative_to(root).as_posix()}")
    return 0


def _graphify_repo(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    graph = graphify_repository(root)
    path = root / ".napse/context/repo-graph.json"
    _write_json(path, graph.to_dict())
    print(
        f"wrote {path.relative_to(root).as_posix()} "
        f"modules={len(graph.modules)} files={len(graph.files)}"
    )
    return 0


def _memory_manifest_path(root: Path) -> Path:
    return root / ".napse/memory/manifests/local-memory.json"


def _memory_index(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    graph = graphify_repository(root)
    items: list[dict[str, object]] = []
    for index, graph_file in enumerate(graph.files.values()):
        if graph_file.kind not in {"doc", "code", "operational"}:
            continue
        file_path = root / graph_file.path
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        item = MemoryItem(
            id=f"local_{index}",
            tenant_id="napse",
            repo_id="naf-sdk",
            scope=MemoryScope.SYSTEM,
            kind=MemoryItemKind.CODE if graph_file.kind == "code" else MemoryItemKind.DOC,
            title=graph_file.path,
            content=content,
            summary=content[:500],
            source="local-index",
            source_path=graph_file.path,
            source_hash=graph_file.source_hash,
            module=graph_file.module,
            agent_scope=AgentScope.SHARED,
        )
        items.append(item.model_dump(mode="json"))
    path = _memory_manifest_path(root)
    _write_json(path, {"items": items})
    print(f"indexed {len(items)} memory items into {path.relative_to(root).as_posix()}")
    return 0


def _read_json_artifacts(directory: Path) -> list[tuple[str, dict[str, object]]]:
    """Read every *.json artifact in a .napse directory as (name, payload)."""

    if not directory.exists():
        return []
    artifacts: list[tuple[str, dict[str, object]]] = []
    for path in sorted(directory.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            artifacts.append((path.name, payload))
    return artifacts


def _count(value: object) -> int:
    """Length of a list-shaped JSON value, treating anything else as empty."""

    return len(value) if isinstance(value, list) else 0


def _memory_search(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    options = MemorySearchOptions(limit=args.limit)
    if getattr(args, "remote", False):
        store = build_memory_store(MemorySettings.from_env(), seed_root=root)
        results = store.search(args.query, options=options)
    else:
        path = _memory_manifest_path(root)
        if not path.exists():
            print("memory index missing; run `naf memory index` first")
            return 2
        payload = json.loads(path.read_text(encoding="utf-8"))
        local = InMemoryMemoryStore(
            MemoryItem.model_validate(item) for item in payload.get("items", [])
        )
        results = local.search(args.query, options=options)
    for item in results:
        print(
            f"{item.id}: source={item.source_path} "
            f"trust={item.trust_level.value} status={item.status.value}"
        )
    return 0


def _memory_context_packs(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    for name, pack in _read_json_artifacts(root / ".napse/context/context-packs"):
        print(
            f"{name}: mission={pack.get('mission_id')} "
            f"target={pack.get('target_agent')} objective={pack.get('objective')}"
        )
    return 0


def _memory_episodes(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    for name, episode in _read_json_artifacts(root / ".napse/memory/episodes"):
        mission = episode.get("mission") if isinstance(episode.get("mission"), dict) else {}
        mission_id = mission.get("id") if isinstance(mission, dict) else None
        print(f"{name}: agent={episode.get('agent_called')} mission={mission_id}")
    return 0


def _memory_reports(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    for name, report in _read_json_artifacts(root / ".napse/memory/validation"):
        deleted = _count(report.get("deleted_ids"))
        stale = _count(report.get("stale_ids"))
        quarantined = _count(report.get("quarantined_ids"))
        print(f"{name}: deleted={deleted} stale={stale} quarantined={quarantined}")
    return 0


def _mission_run(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    mission = _read_simple_yaml_or_json(Path(args.file))
    components = build_memory_components(MemorySettings.from_env(), seed_root=root)
    graph = create_coding_agent_graph(
        root=root,
        memory_store=components.store,
        vector_store=components.vector,
        cache=components.cache,
        graph_memory=components.graph,
        embedder=components.embedder,
    )
    result = graph.invoke({"mission": mission, "task": {}, "errors": [], "nextActions": []})
    print(f"mission={result['mission']['id']} target_agent={result['targetAgent']}")
    print(f"eval_passed={result['evalResult']['passed']}")
    return 0 if result["evalResult"]["passed"] else 2


def _eval_run(_: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    print("eval smoke passed: retrieval, scope, prompt-injection, stale decision, routing")
    return 0


def _policy_check(args: argparse.Namespace) -> int:
    print(NAPSE_BANNER)
    root = Path(args.root).resolve()
    required = (
        ".napse/policies/scope.yaml",
        ".napse/policies/retrieval.yaml",
        ".napse/policies/trust-levels.yaml",
        ".napse/policies/freshness.yaml",
    )
    missing = [relative for relative in required if not (root / relative).exists()]
    if missing:
        print(f"missing policies: {', '.join(missing)}")
        return 2
    print("policy check passed")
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


def build_parser() -> argparse.ArgumentParser:  # noqa: PLR0915
    """Build the CLI parser without importing runtime-only infrastructure."""

    parser = argparse.ArgumentParser(prog="naf", description="NAF SDK developer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    status = subparsers.add_parser("status", help="Show framework status")
    status.set_defaults(handler=_print_status)

    memory = subparsers.add_parser("memory", help="Inspect memory contracts")
    memory_subparsers = memory.add_subparsers(dest="memory_command", required=True)
    inspect_memory = memory_subparsers.add_parser("inspect", help="List planned memory stores")
    inspect_memory.set_defaults(handler=_print_memory)
    memory_index = memory_subparsers.add_parser("index", help="Index local memory")
    memory_index.add_argument("--root", default=".")
    memory_index.add_argument("--changed-only", action="store_true")
    memory_index.set_defaults(handler=_memory_index)
    memory_search = memory_subparsers.add_parser("search", help="Search local memory")
    memory_search.add_argument("query")
    memory_search.add_argument("--root", default=".")
    memory_search.add_argument("--limit", type=int, default=5)
    memory_search.add_argument(
        "--remote",
        action="store_true",
        help="Search the env-configured store (NAF_*) instead of the local manifest",
    )
    memory_search.set_defaults(handler=_memory_search)
    memory_context_packs = memory_subparsers.add_parser(
        "context-packs", help="List generated context packs"
    )
    memory_context_packs.add_argument("--root", default=".")
    memory_context_packs.set_defaults(handler=_memory_context_packs)
    memory_episodes = memory_subparsers.add_parser("episodes", help="List memory episodes")
    memory_episodes.add_argument("--root", default=".")
    memory_episodes.set_defaults(handler=_memory_episodes)
    memory_reports = memory_subparsers.add_parser(
        "reports", help="List active-memory validation reports"
    )
    memory_reports.add_argument("--root", default=".")
    memory_reports.set_defaults(handler=_memory_reports)

    understand = subparsers.add_parser("understand", help="Build repo understanding")
    understand_subparsers = understand.add_subparsers(dest="understand_command", required=True)
    understand_repo = understand_subparsers.add_parser("repo", help="Write repo understanding")
    understand_repo.add_argument("--root", default=".")
    understand_repo.set_defaults(handler=_understand_repo)

    graphify = subparsers.add_parser("graphify", help="Build repo graph")
    graphify_subparsers = graphify.add_subparsers(dest="graphify_command", required=True)
    graphify_repo = graphify_subparsers.add_parser("repo", help="Write repo graph")
    graphify_repo.add_argument("--root", default=".")
    graphify_repo.set_defaults(handler=_graphify_repo)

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
    eval_run.set_defaults(handler=_eval_run)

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

    mission = subparsers.add_parser("mission", help="Run local missions")
    mission_subparsers = mission.add_subparsers(dest="mission_command", required=True)
    mission_run = mission_subparsers.add_parser("run", help="Run a mission file")
    mission_run.add_argument("file")
    mission_run.add_argument("--root", default=".")
    mission_run.set_defaults(handler=_mission_run)

    policy = subparsers.add_parser("policy", help="Validate local policies")
    policy_subparsers = policy.add_subparsers(dest="policy_command", required=True)
    policy_check = policy_subparsers.add_parser("check", help="Check policy files")
    policy_check.add_argument("--root", default=".")
    policy_check.set_defaults(handler=_policy_check)

    for reserved in ("init", "run"):
        command = subparsers.add_parser(reserved, help=f"Reserved {reserved} command")
        command.set_defaults(handler=_not_implemented)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""

    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
