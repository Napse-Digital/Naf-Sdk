"""CI gate for Napse Core skill choreography and assisted-production checkpoints."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MASTER_PROMPT = ROOT / "docs/prompts/NAF_SDK_MASTER_PROMPT.md"
PROGRESS = ROOT / ".napse/progress.md"
SOURCES = ROOT / ".napse/context/sources.yaml"
AGENTS = ROOT / "AGENTS.md"
CLAUDE = ROOT / "CLAUDE.md"

REQUIRED_SKILL_MARKERS = (
    "/context-pack",
    "/memory-retrieve",
    "/review-gate",
    "/checkpoint",
    "/session-summarize",
    "/handoff",
    "/memory-write",
    "/state-sync",
    "/trace-task",
    "/eval-suite",
)

# A production/code change must leave an operational checkpoint. Editorial-only
# documentation and CI maintenance do not force unrelated progress-file churn.
PRODUCTION_PREFIXES = (
    "apps/",
    "packages/",
    "agents/",
    "tests/",
    "infra/",
)
CHECKPOINT_FILES = {
    ".napse/progress.md",
    ".napse/context/sources.yaml",
}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _changed_files() -> set[str]:
    raw = os.environ.get("CI_CHANGED_FILES", "")
    return {line.strip().replace("\\", "/") for line in raw.splitlines() if line.strip()}


def _failures() -> list[str]:
    failures: list[str] = []
    master_prompt = _read(MASTER_PROMPT)
    progress = _read(PROGRESS)
    sources = _read(SOURCES)
    agent_entrypoints = _read(AGENTS) + "\n" + _read(CLAUDE)

    for marker in REQUIRED_SKILL_MARKERS:
        if marker not in master_prompt:
            failures.append(f"Missing skill choreography marker in master prompt: {marker}")

    if "next_agent:" not in progress:
        failures.append("progress.md must record a next_agent block before session close.")

    if "handoff_to_peer:" not in master_prompt:
        failures.append("master prompt must define the Codex/Claude peer handoff output.")

    if "Fim de sessão cruza Codex/Claude" not in agent_entrypoints:
        failures.append("AGENTS.md and CLAUDE.md must expose the peer handoff rule.")

    if "agent_completion:" not in sources or "next_agent_required: true" not in sources:
        failures.append("sources.yaml must record the agent completion rule.")

    changed = _changed_files()
    production_changes = {
        path for path in changed if path.startswith(PRODUCTION_PREFIXES)
    }
    if production_changes and not CHECKPOINT_FILES.issubset(changed):
        missing = sorted(CHECKPOINT_FILES - changed)
        failures.append(
            "Production changes must update the operational checkpoint files: "
            + ", ".join(missing)
        )

    return failures


def main() -> int:
    """Run the choreography gate and print actionable failures."""
    failures = _failures()
    if failures:
        for failure in failures:
            print(f"skill-choreography-gate: {failure}")
        return 1

    print("skill-choreography-gate: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
