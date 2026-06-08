"""Tests for the naf memory read subcommands and --remote search."""

import json

import pytest
from naf_cli.main import main

pytestmark = pytest.mark.unit

_NAF_ENV_VARS = (
    "NAF_DATABASE_URL",
    "NAF_REDIS_URL",
    "NAF_QDRANT_URL",
    "NAF_NEO4J_URL",
)


def test_memory_reports_lists_validation_artifacts(tmp_path, capsys):
    validation = tmp_path / ".napse/memory/validation"
    validation.mkdir(parents=True)
    (validation / "m1.json").write_text(
        json.dumps({"deleted_ids": ["a", "b"], "stale_ids": [], "quarantined_ids": []}),
        encoding="utf-8",
    )

    exit_code = main(["memory", "reports", "--root", str(tmp_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "deleted=2" in output


def test_memory_context_packs_lists_packs(tmp_path, capsys):
    packs = tmp_path / ".napse/context/context-packs"
    packs.mkdir(parents=True)
    (packs / "m1.json").write_text(
        json.dumps({"mission_id": "m1", "target_agent": "codex", "objective": "x"}),
        encoding="utf-8",
    )

    exit_code = main(["memory", "context-packs", "--root", str(tmp_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "mission=m1" in output


def test_memory_search_remote_falls_back_without_database(tmp_path, capsys, monkeypatch):
    for name in _NAF_ENV_VARS:
        monkeypatch.delenv(name, raising=False)

    exit_code = main(["memory", "search", "anything", "--root", str(tmp_path), "--remote"])

    assert exit_code == 0
