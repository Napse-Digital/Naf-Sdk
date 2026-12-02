# Napse Platform — Chavess Engineering Contract

This repository is developed under the Chavess Engineering harness.
The pinned upstream implementation lives at `tooling/chavess`; the project contract lives at `.chavess/`.

## Session entry
1. Read this file, `.chavess/context/product.md`, `.chavess/context/architecture.md`, and `.chavess/progress.md`.
2. Read the active task in `.chavess/tasks/`.
3. Read `.chavess/memory/LEARNINGS.md`.
4. Inspect the current Git branch, working tree and relevant source before editing.

## Roles
- Planner: decomposes work into atomic, verifiable tasks.
- Generator: implements only the approved task scope.
- Evaluator: independently inspects diffs and runs the required gates.
- Fixer: addresses evaluator findings without expanding scope.

## Non-negotiable rules
- Chavess is the engineering harness for every generated implementation and documentation output.
- A task is not DONE until its gates and evidence are recorded by an independent evaluator.
- Keep ordinary coding tasks to at most five changed files. Bulk import/migration tasks must be explicitly identified as mechanical migrations and separately evaluated.
- Use isolated Git branches/worktrees for agent work. Never let a running agent overwrite the runtime executing its own mission.
- Never run untrusted shell strings. Prefer argument arrays, explicit allowlists and bounded timeouts.
- Sensitive actions, external data egress, credential changes, GitHub writes and deployment require explicit grants/approval.
- No secrets in source control, task files, logs or generated documentation.
- Do not mark mocks, stubs or planned integrations as implemented.
- Keep `.chavess/` as the build/engineering contract. Keep `.napse/` for NAF product/runtime operational artifacts; do not merge or rename the two contracts.
- Local runtime is the product invariant. External API use is opt-in and must be visible to the user.

## Required closeout
Record changed files, commands, results, unresolved blockers, and the next task in `.chavess/progress.md`.
Record reusable findings in `.chavess/memory/LEARNINGS.md`.
