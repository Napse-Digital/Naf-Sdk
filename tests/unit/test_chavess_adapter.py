from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace

import pytest
from napse_core.chavess_adapter import ChavessAdapter, ChavessAdapterError


def make_harness(root: Path) -> ChavessAdapter:
    harness = root / "tooling" / "chavess"
    (harness / "cli" / "src").mkdir(parents=True)
    (harness / "package.json").write_text('{"name":"chavess"}', encoding="utf-8")
    (harness / "cli" / "src" / "index.ts").write_text("", encoding="utf-8")
    return ChavessAdapter(root)


def test_adapter_executes_allowlisted_command_with_project_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = make_harness(tmp_path)
    observed: dict[str, object] = {}

    def fake_run(command: Sequence[str], **kwargs: object) -> SimpleNamespace:
        observed["command"] = tuple(command)
        observed.update(kwargs)
        return SimpleNamespace(returncode=0, stdout='{"hasChavess":true}', stderr="")

    monkeypatch.setattr("napse_core.chavess_adapter.subprocess.run", fake_run)
    result = adapter.audit()

    assert result.succeeded is True
    assert result.stdout == '{"hasChavess":true}'
    assert observed["shell"] is False
    assert observed["cwd"] == adapter.harness_root
    actual_command = observed["command"]
    assert isinstance(actual_command, tuple)
    assert actual_command[:4] == (
        "pnpm",
        "chavess",
        "--db",
        str(adapter.database_path),
    )
    assert actual_command[4] == "audit"
    assert "--cwd" in actual_command
    assert adapter.database_path.parent.is_dir()


def test_adapter_rejects_shell_command_override(tmp_path: Path) -> None:
    adapter = make_harness(tmp_path)

    with pytest.raises(ChavessAdapterError, match="reserved"):
        adapter.invoke(["run", "TASK-001", "--command", "echo unsafe"])


def test_adapter_rejects_unknown_command(tmp_path: Path) -> None:
    adapter = make_harness(tmp_path)

    with pytest.raises(ChavessAdapterError, match="not allowlisted"):
        adapter.invoke(["daemon", "start"])


def test_adapter_reports_missing_optional_vendor(tmp_path: Path) -> None:
    adapter = ChavessAdapter(tmp_path)

    with pytest.raises(ChavessAdapterError, match="Optional Chavess source"):
        adapter.audit()


def test_adapter_converts_process_timeout_to_domain_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = make_harness(tmp_path)

    def fake_run(
        command: Sequence[str],
        *,
        timeout: float,
        **kwargs: object,
    ) -> SimpleNamespace:
        raise subprocess.TimeoutExpired(command, timeout=timeout)

    monkeypatch.setattr("napse_core.chavess_adapter.subprocess.run", fake_run)

    with pytest.raises(ChavessAdapterError, match="timed out"):
        adapter.audit()
