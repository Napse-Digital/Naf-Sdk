from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace

import pytest

from naf_sdk.coding_agent.runtimes import (
    CodingRuntime,
    CodingRuntimePolicyError,
    CodingRuntimeRequest,
    WorkspacePermission,
    build_runtime_command,
    prepare_coding_worktree,
    run_coding_runtime,
)


def make_repo(tmp_path: Path) -> tuple[Path, Path]:
    repository = tmp_path / "repo"
    repository.mkdir()
    workspace = repository / ".napse" / "worktrees" / "mission-1"
    workspace.mkdir(parents=True)
    return repository, workspace


def make_request(
    repository: Path,
    workspace: Path,
    **overrides: object,
) -> CodingRuntimeRequest:
    values: dict[str, object] = {
        "runtime": CodingRuntime.CODEX,
        "repository_root": repository,
        "workspace_path": workspace,
        "prompt": "Implement the approved task.",
    }
    values.update(overrides)
    return CodingRuntimeRequest(**values)  # type: ignore[arg-type]


def test_codex_local_command_uses_read_only_sandbox_and_local_provider(
    tmp_path: Path,
) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(repository, workspace)

    command = build_runtime_command(request, "/usr/bin/codex", workspace)

    assert command[:3] == ("/usr/bin/codex", "exec", "--json")
    assert command[command.index("--sandbox") + 1] == "read-only"
    assert command[-4:] == ("--oss", "--local-provider", "ollama", "-")


def test_codex_writable_command_uses_workspace_write_sandbox(
    tmp_path: Path,
) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(
        repository,
        workspace,
        permission=WorkspacePermission.WORKSPACE_WRITE,
        approved_write=True,
        write_approval_id="approval-001",
    )

    command = build_runtime_command(request, "codex", workspace)

    assert command[command.index("--sandbox") + 1] == "workspace-write"


def test_writable_execution_rejects_unapproved_request(tmp_path: Path) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(
        repository,
        workspace,
        permission=WorkspacePermission.WORKSPACE_WRITE,
    )

    with pytest.raises(CodingRuntimePolicyError, match="approval identifier"):
        run_coding_runtime(request)


def test_writable_execution_rejects_repository_root(tmp_path: Path) -> None:
    repository, _ = make_repo(tmp_path)
    request = make_request(
        repository,
        repository,
        permission=WorkspacePermission.WORKSPACE_WRITE,
        approved_write=True,
        write_approval_id="approval-001",
    )

    with pytest.raises(CodingRuntimePolicyError, match="isolated"):
        run_coding_runtime(request)


def test_external_egress_requires_approval_reference(tmp_path: Path) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(repository, workspace, allow_external_egress=True)

    with pytest.raises(CodingRuntimePolicyError, match="approval identifier"):
        run_coding_runtime(request)


def test_local_claude_code_requires_loopback_model_endpoint(tmp_path: Path) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(
        repository,
        workspace,
        runtime=CodingRuntime.CLAUDE_CODE,
        local_model_base_url="https://api.anthropic.com",
    )

    with pytest.raises(CodingRuntimePolicyError, match="loopback"):
        run_coding_runtime(request)


def test_claude_code_local_command_uses_plan_mode(tmp_path: Path) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(
        repository,
        workspace,
        runtime=CodingRuntime.CLAUDE_CODE,
        local_model_base_url="http://127.0.0.1:1234",
    )

    command = build_runtime_command(request, "claude", workspace)

    assert command[:4] == ("claude", "-p", "--output-format", "json")
    assert command[-2:] == ("plan", request.prompt)


def test_process_is_invoked_without_shell_and_with_filtered_environment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(repository, workspace)
    observed: dict[str, object] = {}

    monkeypatch.setattr(
        "naf_sdk.coding_agent.runtimes.shutil.which",
        lambda _: "/usr/bin/codex",
    )

    def fake_run(command: Sequence[str], **kwargs: object) -> SimpleNamespace:
        observed["command"] = tuple(command)
        observed.update(kwargs)
        return SimpleNamespace(
            returncode=0,
            stdout='{"type":"thread.started"}\n{"type":"turn.completed","status":"completed"}',
            stderr="",
        )

    monkeypatch.setattr("naf_sdk.coding_agent.runtimes.subprocess.run", fake_run)
    result = run_coding_runtime(request)

    assert result.status == "succeeded"
    assert result.events[0]["type"] == "thread.started"
    assert observed["shell"] is False
    environment = observed["env"]
    assert isinstance(environment, dict)
    assert "OPENAI_API_KEY" not in environment
    assert observed["cwd"] == workspace


def test_timeout_is_reported(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository, workspace = make_repo(tmp_path)
    request = make_request(
        repository,
        workspace,
        allow_external_egress=True,
        external_egress_approval_id="egress-approval-1",
    )
    monkeypatch.setattr(
        "naf_sdk.coding_agent.runtimes.shutil.which",
        lambda _: "/usr/bin/codex",
    )

    def fake_run(command: Sequence[str], **kwargs: object) -> None:
        timeout = kwargs.get("timeout", 1)
        assert isinstance(timeout, int | float)
        raise subprocess.TimeoutExpired(list(command), timeout, output="partial")

    monkeypatch.setattr("naf_sdk.coding_agent.runtimes.subprocess.run", fake_run)
    result = run_coding_runtime(request)

    assert result.status == "timed_out"
    assert result.error is not None


def test_prepare_worktree_uses_git_argument_array_and_local_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = tmp_path / "repo"
    repository.mkdir()
    observed: dict[str, object] = {}

    def fake_run(command: Sequence[str], **kwargs: object) -> SimpleNamespace:
        observed["command"] = tuple(command)
        observed.update(kwargs)
        Path(command[7]).mkdir(parents=True)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("naf_sdk.coding_agent.runtimes.subprocess.run", fake_run)
    result = prepare_coding_worktree(repository, "mission-1")

    assert result.branch == "agent/mission-1"
    assert result.path == repository / ".napse" / "worktrees" / "mission-1"
    assert observed["shell"] is False


def test_prepare_worktree_rejects_path_traversal(tmp_path: Path) -> None:
    repository = tmp_path / "repo"
    repository.mkdir()

    with pytest.raises(CodingRuntimePolicyError, match="Mission identifier"):
        prepare_coding_worktree(repository, "../outside")
