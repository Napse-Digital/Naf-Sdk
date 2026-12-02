from __future__ import annotations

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


def test_adapter_executes_allowlisted_command_without_a_shell(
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
    assert "--cwd" in actual_command


def test_adapter_rejects_shell_command_override(tmp_path: Path) -> None:
    adapter = make_harness(tmp_path)

    with pytest.raises(ChavessAdapterError, match="reserved"):
        adapter.invoke(["run", "TASK-001", "--command", "echo unsafe"])


def test_adapter_rejects_unknown_command(tmp_path: Path) -> None:
    adapter = make_harness(tmp_path)

    with pytest.raises(ChavessAdapterError, match="not allowlisted"):
        adapter.invoke(["daemon", "start"])


def test_adapter_reports_missing_submodule(tmp_path: Path) -> None:
    adapter = ChavessAdapter(tmp_path)

    with pytest.raises(ChavessAdapterError, match="submodule"):
        adapter.audit()
