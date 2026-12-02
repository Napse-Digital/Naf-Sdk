# Historical Chavess Context Snapshot — 2026-12-02

The former repository-root .chavess/ directory mixed temporary harness state
with project context, task records, and progress notes. It has been retired as
a tracked requirement. Its original contents remain recoverable in Git history
at commit 3bc0a5bb9495c080fd855f48c5b6f49b3a4f6bd4 under these paths:

- .chavess/AGENTS.md
- .chavess/config.json
- .chavess/context/architecture.md and product.md
- .chavess/memory/LEARNINGS.md
- .chavess/progress.md
- .chavess/tasks/MISSION-001-local-platform-consolidation.md
- .chavess/tasks/MISSION-002-local-coding-runtimes.md
- .chavess/tasks/TASK-001-import-desktop-and-harness.md
- .chavess/tasks/TASK-002-chavess-adapter.md
- .chavess/tasks/TASK-003-local-external-api-policy.md
- .chavess/tasks/TASK-004-local-coding-agent-runtimes.md

These files are historical source material, not an active task queue or
authoritative product contract. The authoritative boundary is now documented in
docs/engineering/chavess.md, .napse/context/product.md, and
.napse/context/architecture.md. The old progress file contained duplicate
task entries and status claims that were not all backed by current CI evidence;
do not use it to infer completion.
