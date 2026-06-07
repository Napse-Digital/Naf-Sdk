"""CLI behavior tests for Graphify, memory, policy and mission commands."""

from pathlib import Path

import pytest
from naf_cli.main import main

pytestmark = pytest.mark.unit


def test_graphify_repo_cli_writes_repo_graph(tmp_path: Path, capsys):
    (tmp_path / "packages/core/src").mkdir(parents=True)
    (tmp_path / "packages/core/src/mod.py").write_text("def run(): pass\n")

    exit_code = main(["graphify", "repo", "--root", str(tmp_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "repo-graph.json" in output
    assert (tmp_path / ".napse/context/repo-graph.json").exists()


def test_mission_run_cli_executes_graph(tmp_path: Path, capsys):
    mission = tmp_path / "mission.yaml"
    mission.write_text(
        "id: mission-cli\n"
        "title: CLI mission\n"
        "tenantId: napse\n"
        "repoId: naf-sdk\n"
        "objective: Add backend API route\n"
    )
    (tmp_path / "apps/api/src").mkdir(parents=True)
    (tmp_path / "apps/api/src/main.py").write_text("app = object()\n")

    exit_code = main(["mission", "run", str(mission), "--root", str(tmp_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "target_agent=codex" in output
    assert (tmp_path / ".napse/memory/episodes/mission-cli.json").exists()


def test_policy_check_cli_passes_initial_policy_files(capsys):
    exit_code = main(["policy", "check", "--root", "."])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "policy check passed" in output
