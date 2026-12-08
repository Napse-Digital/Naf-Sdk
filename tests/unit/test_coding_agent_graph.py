"""Smoke tests for the local-first coding-agent LangGraph."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from naf_sdk.coding_agent.runtimes import CodingRuntime, WorkspacePermission
from naf_sdk.runtime.coding_agent import create_coding_agent_graph

pytestmark = pytest.mark.unit


def test_coding_agent_graph_routes_codex_and_writes_episode(tmp_path: Path):
    (tmp_path / "packages/core/src/naf_sdk/runtime").mkdir(parents=True)
    (tmp_path / "packages/core/src/naf_sdk/runtime/graph.py").write_text("def graph(): pass\n")
    graph = create_coding_agent_graph(root=tmp_path)

    result = graph.invoke(
        {
            "mission": {
                "id": "mission-1",
                "title": "Implement API memory route",
                "objective": "Add backend API and memory contract",
                "tenantId": "napse",
                "repoId": "naf-sdk",
            },
            "task": {},
            "errors": [],
            "nextActions": [],
        }
    )

    assert result["targetAgent"] == "codex"
    assert result["codexResult"]["status"] == "planned"
    assert any("GitHub Issue" in step for step in result["codexResult"]["plan"])
    assert all(
        "Notion" not in step and "Linear" not in step
        for step in result["codexResult"]["plan"]
    )
    assert result["evalResult"]["passed"] is True
    episode = tmp_path / ".napse/memory/episodes/mission-1.json"
    assert episode.exists()
    assert "GitHub Issue" in episode.read_text(encoding="utf-8")


def test_coding_agent_graph_frontend_task_generates_claude_handoff(tmp_path: Path):
    (tmp_path / "apps/web/src/app").mkdir(parents=True)
    (tmp_path / "apps/web/src/app/page.tsx").write_text("export default function Page() {}\n")
    graph = create_coding_agent_graph(root=tmp_path)

    result = graph.invoke(
        {
            "mission": {
                "id": "mission-frontend",
                "title": "Build settings page",
                "objective": "Create frontend page in apps/web",
                "tenantId": "napse",
                "repoId": "naf-sdk",
            },
            "task": {},
            "errors": [],
            "nextActions": [],
        }
    )

    assert result["targetAgent"] == "claude"
    handoff = tmp_path / ".napse/missions/handoffs/mission-frontend-claude.yaml"
    assert handoff.exists()
    assert "GitHub Issue" in handoff.read_text(encoding="utf-8")


def test_coding_agent_graph_executes_codex_only_when_explicitly_enabled(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    (tmp_path / "packages/core/src/naf_sdk/runtime").mkdir(parents=True)
    (tmp_path / "packages/core/src/naf_sdk/runtime/graph.py").write_text("def graph(): pass\n")
    observed: dict[str, object] = {}

    def fake_run(request):
        observed["runtime"] = request.runtime
        observed["permission"] = request.permission
        observed["workspace"] = request.workspace_path
        return SimpleNamespace(
            to_dict=lambda: {
                "runtime": request.runtime.value,
                "status": "succeeded",
                "permission": request.permission.value,
            }
        )

    monkeypatch.setattr(
        "naf_sdk.runtime.coding_agent.graph.run_coding_runtime",
        fake_run,
    )
    graph = create_coding_agent_graph(root=tmp_path)
    result = graph.invoke(
        {
            "mission": {
                "id": "mission-execute",
                "title": "Inspect local coding runtime",
                "objective": "Implement backend coding runtime adapter",
                "tenantId": "napse",
                "repoId": "naf-sdk",
            },
            "task": {"objective": "Implement backend coding runtime adapter"},
            "execution": {
                "enabled": True,
                "permission": WorkspacePermission.READ_ONLY.value,
                "local_model_provider": "ollama",
            },
            "errors": [],
            "nextActions": [],
        }
    )

    assert observed["runtime"] == CodingRuntime.CODEX
    assert observed["permission"] == WorkspacePermission.READ_ONLY
    assert observed["workspace"] == tmp_path
    assert result["codexResult"]["status"] == "succeeded"
    assert result["evalResult"]["checks"]["runtime_completed"] is True
    assert result["evalResult"]["passed"] is True
