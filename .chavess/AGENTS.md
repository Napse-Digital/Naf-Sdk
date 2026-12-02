# Napse Platform — Chavess Engineering Contract

This repository vendors the upstream Chavess Engineering harness at
`tooling/chavess`. Its source snapshot and provenance are recorded in
`tooling/chavess/UPSTREAM.md`. The project-local contract lives in `.chavess/`.

## Required reading
1. Read `tooling/chavess/references/HARNESS.md`.
2. Read `tooling/chavess/references/SKILL.md`.
3. Read `tooling/chavess/references/agents-template.md`.
4. Read this file, `.chavess/context/product.md`, `.chavess/context/architecture.md`, and `.chavess/progress.md`.
5. Read the active mission/task in `.chavess/tasks/` and `.chavess/memory/LEARNINGS.md`.
6. Read `.napse/progress.md` before modifying the NAF runtime.

## Session entry
- Run `bash .chavess/init.sh` after a clean clone or harness update.
- Use the Chavess CLI for project audit, mission/task registration, gates and evaluation.
- Use Planner, Generator, Evaluator and Fixer as separate roles.
- An Evaluator must inspect the Generator's result independently.
- Record evidence in `.chavess/progress.md` and reusable findings in `.chavess/memory/LEARNINGS.md`.

## Non-negotiable rules
- Chavess is the engineering harness for every generated implementation and documentation output.
- A task is not DONE until its gates and evidence are recorded by an independent Evaluator.
- Keep ordinary coding tasks to at most five changed files. Bulk import/migration tasks must be explicitly identified as mechanical migrations and separately evaluated.
- Use isolated Git branches/worktrees for agent work. Never let a running agent overwrite the runtime executing its own mission.
- Never run untrusted shell strings. Prefer argument arrays, explicit allowlists and bounded timeouts.
- Sensitive actions, external data egress, credential changes, GitHub writes and deployment require explicit grants/approval.
- No secrets in source control, task files, logs or generated documentation.
- Do not mark mocks, stubs or planned integrations as implemented.
- Keep `.chavess/` as the engineering contract. Keep `.napse/` for NAF product/runtime operational artifacts; do not merge or rename the two contracts.
- Local runtime is the product invariant. External API use is opt-in and must be visible to the user.

## Local product boundary
- Napse Desktop, local Web, NAF API, workers, agents, coding runtimes and persistence execute on the user's machine.
- GitHub, OpenRouter, Anthropic/Claude and OpenAI are optional outbound APIs initiated by local processes.
- Ollama is accessed via its local API.
- Codex and Claude Code are local coding-agent runtimes, not model providers.
- No hosted Napse execution mode and no silent cloud fallback.

## Required closeout
Record changed files, commands, results, unresolved blockers, and the next task in
`.chavess/progress.md`. Record operational handoff state in `.napse/progress.md`.
