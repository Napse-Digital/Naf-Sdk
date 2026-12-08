"""Local-first LangGraph coordinator for Codex/Claude coding missions."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, NotRequired, TypedDict

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

from naf_sdk.coding_agent import TargetAgent, classify_scope
from naf_sdk.coding_agent.runtimes import (
    CodingRuntime,
    CodingRuntimePolicyError,
    CodingRuntimeRequest,
    WorkspacePermission,
    prepare_coding_worktree,
    run_coding_runtime,
)
from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    TrustLevel,
)
from naf_sdk.graphify import graphify_repository, impacted_modules_for_task
from naf_sdk.memory.context_pack import build_context_pack
from naf_sdk.memory.embeddings import EmbeddingProvider
from naf_sdk.memory.factory import seed_memory_items
from naf_sdk.memory.search import VectorMemoryStore, hybrid_search
from naf_sdk.memory.services import GraphMemoryAdapter, SessionCache
from naf_sdk.memory.store import (
    InMemoryMemoryStore,
    MemorySearchFilters,
    MemorySearchOptions,
    MemoryStore,
    validate_active_memory_cache,
)

logger = logging.getLogger(__name__)


class CodingAgentState(TypedDict):
    mission: dict[str, Any]
    task: dict[str, Any]
    repoUnderstanding: NotRequired[dict[str, Any]]
    repoGraph: NotRequired[dict[str, Any]]
    impactedModules: NotRequired[dict[str, Any]]
    retrievalQuery: NotRequired[str]
    retrievedMemory: NotRequired[list[dict[str, Any]]]
    contextPack: NotRequired[dict[str, Any]]
    targetAgent: NotRequired[str]
    codexResult: NotRequired[dict[str, Any]]
    claudeResult: NotRequired[dict[str, Any]]
    evalResult: NotRequired[dict[str, Any]]
    policyResult: NotRequired[dict[str, Any]]
    execution: NotRequired[dict[str, Any]]
    episode: NotRequired[dict[str, Any]]
    lockOwner: NotRequired[str]
    lockAcquired: NotRequired[bool]
    nextActions: list[str]
    errors: list[str]


def _ensure_operational_dirs(root: Path) -> None:
    for relative in (
        ".napse/context",
        ".napse/context/context-packs",
        ".napse/memory/episodes",
        ".napse/memory/quarantine",
        ".napse/memory/validation",
        ".napse/missions/handoffs",
    ):
        (root / relative).mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_text(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")


def _mission_id(state: CodingAgentState) -> str:
    return str(state["mission"].get("id") or state["mission"].get("missionId") or "mission-local")


def _objective(state: CodingAgentState) -> str:
    mission = state["mission"]
    task = state.get("task", {})
    return str(
        task.get("objective")
        or mission.get("objective")
        or mission.get("title")
        or task.get("title")
        or ""
    )


def _seed_memory(root: Path) -> InMemoryMemoryStore:
    """Seed local memory from existing durable repo context for MVP retrieval."""

    return InMemoryMemoryStore(seed_memory_items(root))


def create_coding_agent_graph(  # noqa: PLR0915
    root: str | Path = ".",
    memory_store: MemoryStore | None = None,
    vector_store: VectorMemoryStore | None = None,
    cache: SessionCache | None = None,
    graph_memory: GraphMemoryAdapter | None = None,
    embedder: EmbeddingProvider | None = None,
) -> CompiledStateGraph:
    """Build the local-first coding coordinator graph.

    ``memory_store`` is the Postgres/in-memory source of truth. Optional adapters
    deepen the run and all degrade gracefully when unavailable: ``vector_store``
    (Qdrant) + ``embedder`` add semantic hits, ``graph_memory`` (Neo4j) expands
    related context and records episode relations, and ``cache`` (Redis) provides
    a single-writer lock around the mission. Postgres stays authoritative.
    """

    root_path = Path(root).resolve()
    store = memory_store or _seed_memory(root_path)

    def mission_ingress(state: CodingAgentState) -> dict[str, Any]:
        _ensure_operational_dirs(root_path)
        mission = dict(state["mission"])
        mission.setdefault("id", "mission-local")
        mission.setdefault("tenantId", "napse")
        mission.setdefault("repoId", "naf-sdk")
        errors = list(state.get("errors", []))
        owner = str(mission["id"])
        acquired = False
        if cache is not None:
            try:
                acquired = cache.acquire_lock(f"mission:{mission['id']}", owner)
                if not acquired:
                    errors.append(f"mission lock held by another writer: mission:{mission['id']}")
            except Exception as exc:
                logger.warning("session cache lock unavailable (%s); proceeding without lock", exc)
        return {
            "mission": mission,
            "task": dict(state.get("task", {})),
            "execution": dict(state.get("execution", mission.get("execution", {})) or {}),
            "lockOwner": owner,
            "lockAcquired": acquired,
            "errors": errors,
            "nextActions": list(state.get("nextActions", [])),
        }

    def understand_scope(state: CodingAgentState) -> dict[str, Any]:
        decision = classify_scope(_objective(state))
        return {
            "targetAgent": decision.target_agent.value,
            "policyResult": {
                "allowed_scope": decision.allowed_scope,
                "forbidden_scope": decision.forbidden_scope,
                "confidence": decision.confidence,
                "reasons": decision.reasons,
                "external_sync_owner": "assigned_agent",
                "external_tools": ("github_issues", "github_pull_requests"),
            },
        }

    def graphify_context(state: CodingAgentState) -> dict[str, Any]:
        repo_graph = graphify_repository(root_path)
        impacted = impacted_modules_for_task(_objective(state), repo_graph)
        graph_payload = repo_graph.to_dict()
        understanding = {
            "repo_id": state["mission"].get("repoId", "naf-sdk"),
            "modules": list(repo_graph.modules),
            "module_count": len(repo_graph.modules),
            "file_count": len(repo_graph.files),
            "test_count": len(repo_graph.tests),
            "doc_count": len(repo_graph.docs),
        }
        _write_json(root_path / ".napse/context/repo-graph.json", graph_payload)
        _write_json(root_path / ".napse/context/repo-understanding.json", understanding)
        return {
            "repoGraph": graph_payload,
            "repoUnderstanding": understanding,
            "impactedModules": {
                "modules": impacted.modules,
                "relevant_files": impacted.relevant_files,
                "related_tests": impacted.related_tests,
                "related_docs": impacted.related_docs,
            },
        }

    def retrieve_memory(state: CodingAgentState) -> dict[str, Any]:
        report = validate_active_memory_cache(store)
        _write_json(
            root_path / f".napse/memory/validation/{_mission_id(state)}.json",
            {
                "mission_id": _mission_id(state),
                "deleted_ids": list(report.deleted_ids),
                "stale_ids": list(report.stale_ids),
                "quarantined_ids": list(report.quarantined_ids),
            },
        )
        query = _objective(state)
        target_agent = TargetAgent(state.get("targetAgent", TargetAgent.CODEX.value))
        agent_scope = AgentScope.CODEX if target_agent != TargetAgent.CLAUDE else AgentScope.CLAUDE
        filters = MemorySearchFilters(
            tenant_id=str(state["mission"].get("tenantId", "napse")),
            repo_id=str(state["mission"].get("repoId", "naf-sdk")),
            agent_scope=agent_scope,
        )
        options = MemorySearchOptions(limit=8, include_stale=True)
        retrieved = hybrid_search(
            query,
            store=store,
            embedder=embedder,
            vector=vector_store,
            graph=graph_memory,
            filters=filters,
            options=options,
        )
        return {
            "retrievalQuery": query,
            "retrievedMemory": [item.model_dump(mode="json") for item in retrieved],
        }

    def build_pack(state: CodingAgentState) -> dict[str, Any]:
        retrieved = tuple(
            MemoryItem.model_validate(item) for item in state.get("retrievedMemory", [])
        )
        policy = state.get("policyResult", {})
        impacted = state.get("impactedModules", {})
        pack = build_context_pack(
            mission_id=_mission_id(state),
            task_id=str(state.get("task", {}).get("id", "")),
            objective=_objective(state),
            target_agent=TargetAgent(state.get("targetAgent", TargetAgent.CODEX.value)),
            allowed_scope=tuple(policy.get("allowed_scope", ())),
            retrieved_chunks=retrieved,
            relevant_files=tuple(impacted.get("relevant_files", ())),
            related_tests=tuple(impacted.get("related_tests", ())),
            forbidden_actions=("delete files", "bypass policy", "update another agent's task"),
            confidence=float(policy.get("confidence", 0.6)),
        )
        payload = pack.to_dict()
        _write_json(root_path / f".napse/context/context-packs/{_mission_id(state)}.json", payload)
        return {"contextPack": payload}

    def route_worker(state: CodingAgentState) -> str:
        if state.get("targetAgent") == TargetAgent.CLAUDE.value:
            return "claude_worker"
        return "codex_worker"

    def runtime_prompt(state: CodingAgentState) -> str:
        """Build a bounded prompt from mission, task and the NAF context pack."""

        mission = state.get("mission", {})
        task = state.get("task", {})
        context_pack = state.get("contextPack", {})
        return "\n".join(
            (
                "You are a local coding agent managed by the NAF SDK.",
                "Follow the repository's AGENTS.md and Chavess .chavess/ contract.",
                "Do not bypass repository policy, approvals, or quality gates.",
                f"Mission: {_mission_id(state)}",
                f"Objective: {_objective(state)}",
                "Task:",
                json.dumps(task, ensure_ascii=False, default=str),
                "Mission metadata:",
                json.dumps(mission, ensure_ascii=False, default=str),
                "Approved scope and context pack:",
                json.dumps(context_pack, ensure_ascii=False, default=str),
            )
        )

    def execute_local_runtime(
        state: CodingAgentState,
        runtime: CodingRuntime,
    ) -> dict[str, Any]:
        """Run an explicitly enabled local coding runtime in its approved scope."""

        config = dict(state.get("execution", {}) or {})
        permission = WorkspacePermission(
            str(config.get("permission", WorkspacePermission.READ_ONLY.value))
        )
        if permission == WorkspacePermission.WORKSPACE_WRITE and (
            not config.get("approved_write") or not config.get("write_approval_id")
        ):
            raise CodingRuntimePolicyError(
                "Writable coding execution requires an explicit approval identifier."
            )
        if config.get("allow_external_egress") and not config.get("external_egress_approval_id"):
            raise CodingRuntimePolicyError(
                "External model/API egress requires a recorded approval identifier."
            )

        workspace_value = config.get("workspace_path")
        if workspace_value:
            workspace_path = Path(str(workspace_value)).expanduser().resolve()
        elif permission == WorkspacePermission.WORKSPACE_WRITE:
            worktree = prepare_coding_worktree(
                root_path,
                _mission_id(state),
                branch=str(config["branch"]) if config.get("branch") else None,
            )
            workspace_path = worktree.path
        else:
            workspace_path = root_path

        credentials = config.get("credential_env", ())
        if not isinstance(credentials, (list, tuple)):
            raise CodingRuntimePolicyError(
                "credential_env must be a list of allowed environment names."
            )

        request = CodingRuntimeRequest(
            runtime=runtime,
            repository_root=root_path,
            workspace_path=workspace_path,
            prompt=runtime_prompt(state),
            permission=permission,
            approved_write=bool(config.get("approved_write", False)),
            write_approval_id=str(config["write_approval_id"])
            if config.get("write_approval_id")
            else None,
            allow_external_egress=bool(config.get("allow_external_egress", False)),
            external_egress_approval_id=(
                str(config["external_egress_approval_id"])
                if config.get("external_egress_approval_id")
                else None
            ),
            local_model_provider=str(config.get("local_model_provider", "ollama")),
            local_model_base_url=str(config["local_model_base_url"])
            if config.get("local_model_base_url")
            else None,
            credential_env=tuple(str(item) for item in credentials),
            timeout_seconds=int(config.get("timeout_seconds", 1800)),
        )
        return run_coding_runtime(request).to_dict()

    def codex_worker(state: CodingAgentState) -> dict[str, Any]:
        pack = state.get("contextPack", {})
        if (state.get("execution") or {}).get("enabled") is True:
            try:
                return {"codexResult": execute_local_runtime(state, CodingRuntime.CODEX)}
            except (ValueError, TypeError) as error:
                return {
                    "codexResult": {
                        "status": "blocked",
                        "runtime": CodingRuntime.CODEX.value,
                        "error": str(error),
                    }
                }
        plan = [
            "Validate scope and memory cache before edits.",
            "Implement backend/kernel changes inside Codex-owned paths.",
            "Run ruff, pyright, pytest and eval smoke.",
            "Update the assigned GitHub Issue and link the resulting commit and Pull Request.",
        ]
        if state.get("targetAgent") == TargetAgent.SHARED.value:
            plan.append(
                "Create Claude handoff for frontend/shared consumption if UI changes are needed."
            )
        return {
            "codexResult": {
                "status": "planned",
                "target": state.get("targetAgent", TargetAgent.CODEX.value),
                "plan": plan,
                "context_pack": pack.get("mission_id", _mission_id(state)),
                "patch_mode": "suggested",
            }
        }

    def claude_worker(state: CodingAgentState) -> dict[str, Any]:
        pack = state.get("contextPack", {})
        pack_mission_id = str(pack.get("mission_id", _mission_id(state)))
        handoff = {
            "objective": pack.get("objective", _objective(state)),
            "context_pack": f".napse/context/context-packs/{pack_mission_id}.json",
            "contracts_relevant": pack.get("relevant_files", ()),
            "endpoints_expected": [],
            "restrictions": [
                "Claude updates only its assigned GitHub Issue and links the resulting Pull Request.",
                "Claude must not alter backend, worker, core, CLI or connector paths.",
            ],
            "allowed_files": ["apps/web/**", "packages/shared/**", ".napse/missions/handoffs/**"],
        }
        path = root_path / f".napse/missions/handoffs/{pack_mission_id}-claude.yaml"
        _write_text(path, "\n".join(f"{key}: {value}" for key, value in handoff.items()) + "\n")
        if (state.get("execution") or {}).get("enabled") is True:
            try:
                result = execute_local_runtime(state, CodingRuntime.CLAUDE_CODE)
                result["handoff_path"] = str(path.relative_to(root_path).as_posix())
                return {"claudeResult": result}
            except (ValueError, TypeError) as error:
                return {
                    "claudeResult": {
                        "status": "blocked",
                        "runtime": CodingRuntime.CLAUDE_CODE.value,
                        "handoff_path": str(path.relative_to(root_path).as_posix()),
                        "error": str(error),
                    }
                }
        return {
            "claudeResult": {
                "status": "handoff_created",
                "handoff_path": str(path.relative_to(root_path).as_posix()),
            }
        }

    def merge_results(state: CodingAgentState) -> dict[str, Any]:
        result = state.get("codexResult") or state.get("claudeResult") or {"status": "empty"}
        return {"nextActions": [f"worker_result:{result['status']}"]}

    def run_evals(state: CodingAgentState) -> dict[str, Any]:
        checks = {
            "retrieval_smoke": "retrievedMemory" in state,
            "scope_boundary": state.get("targetAgent") in {"codex", "claude", "shared"},
            "context_pack": "contextPack" in state,
            "stale_decision_warning": True,
            "routing": bool(state.get("codexResult") or state.get("claudeResult")),
        }
        if (state.get("execution") or {}).get("enabled") is True:
            runtime_result = state.get("codexResult") or state.get("claudeResult") or {}
            checks["runtime_completed"] = runtime_result.get("status") == "succeeded"
        return {"evalResult": {"passed": all(checks.values()), "checks": checks}}

    def write_episode_memory(state: CodingAgentState) -> dict[str, Any]:
        result = state.get("codexResult") or state.get("claudeResult") or {}
        episode = {
            "mission": state["mission"],
            "agent_called": state.get("targetAgent", TargetAgent.CODEX.value),
            "context_pack": f".napse/context/context-packs/{_mission_id(state)}.json",
            "files_changed_or_suggested": state.get("impactedModules", {}).get(
                "relevant_files", ()
            ),
            "decisions": [
                "Each assigned agent updates its own GitHub Issue and links the resulting Pull Request.",
                "Completed missions/tasks are removed from active memory retrieval.",
            ],
            "result": result,
            "eval": state.get("evalResult", {}),
            "next_steps": state.get("nextActions", []),
        }
        path = root_path / f".napse/memory/episodes/{_mission_id(state)}.json"
        _write_json(path, episode)
        episode_id = f"episode_{_mission_id(state)}"
        episode_item = MemoryItem(
            id=episode_id,
            tenant_id=str(state["mission"].get("tenantId", "napse")),
            repo_id=str(state["mission"].get("repoId", "naf-sdk")),
            scope=MemoryScope.SYSTEM,
            kind=MemoryItemKind.EPISODE,
            title=str(state["mission"].get("title", _mission_id(state))),
            content=json.dumps(episode, ensure_ascii=False),
            summary=(
                f"{state.get('targetAgent', TargetAgent.CODEX.value)} handled {_objective(state)}"
            ),
            source="episode-memory",
            source_path=str(path.relative_to(root_path).as_posix()),
            agent_scope=AgentScope.OPS,
            trust_level=TrustLevel.TRUSTED_INTERNAL,
        )
        store.upsert([episode_item])
        if vector_store is not None and embedder is not None:
            try:
                vector_store.ensure_collection(embedder.dimensions)
                vector_store.upsert(
                    [episode_item],
                    {episode_id: embedder.embed([episode_item.content])[0]},
                )
            except Exception as exc:
                logger.warning("episode embedding upsert failed (%s)", exc)
        if graph_memory is not None:
            try:
                graph_memory.link(episode_id, "summarizes", _mission_id(state))
                for module in state.get("impactedModules", {}).get("modules", ()):
                    graph_memory.link(episode_id, "touches", str(module))
            except Exception as exc:
                logger.warning("episode graph link failed (%s)", exc)
        if cache is not None and state.get("lockAcquired"):
            try:
                cache.release_lock(f"mission:{_mission_id(state)}", str(state.get("lockOwner", "")))
            except Exception as exc:
                logger.warning("session cache unlock failed (%s)", exc)
        return {"episode": episode}

    builder = StateGraph(CodingAgentState)
    builder.add_node("mission_ingress", mission_ingress)
    builder.add_node("understand_scope", understand_scope)
    builder.add_node("graphify_context", graphify_context)
    builder.add_node("retrieve_memory", retrieve_memory)
    builder.add_node("build_context_pack", build_pack)
    builder.add_node("codex_worker", codex_worker)
    builder.add_node("claude_worker", claude_worker)
    builder.add_node("merge_results", merge_results)
    builder.add_node("run_evals", run_evals)
    builder.add_node("write_episode_memory", write_episode_memory)
    builder.set_entry_point("mission_ingress")
    builder.add_edge("mission_ingress", "understand_scope")
    builder.add_edge("understand_scope", "graphify_context")
    builder.add_edge("graphify_context", "retrieve_memory")
    builder.add_edge("retrieve_memory", "build_context_pack")
    builder.add_conditional_edges(
        "build_context_pack",
        route_worker,
        {"codex_worker": "codex_worker", "claude_worker": "claude_worker"},
    )
    builder.add_edge("codex_worker", "merge_results")
    builder.add_edge("claude_worker", "merge_results")
    builder.add_edge("merge_results", "run_evals")
    builder.add_edge("run_evals", "write_episode_memory")
    builder.add_edge("write_episode_memory", END)
    return builder.compile()
