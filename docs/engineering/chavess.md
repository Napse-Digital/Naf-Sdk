# Chavess — Optional Engineering Harness

## Responsibility boundary

- NAF SDK owns agent identity, agent construction, capabilities, configuration,
  runtime, governance, and persistent agent memory.
- Chavess is an optional software-engineering harness. It can help engineering
  agents plan work, execute tasks, run quality gates, evaluate changes, and keep
  temporary project/session context.
- Napse Desktop and the local Web UI are product interfaces; neither depends on
  Chavess to start or operate.
- Chavess is not a NAF runtime, agent factory, identity registry, or universal
  dependency for all NAF agents.

The repository must remain buildable, testable, and maintainable if Chavess is
unavailable or removed. The NAF-facing adapter is an optional integration and
must fail clearly when its vendor is unavailable; it must never block normal
NAF operation.

## Source and local state

- tooling/chavess/ is the vendored upstream source snapshot. It is versioned,
  pinned, and updated through a reviewed change.
- .chavess/ is generated local engineering context and operational state. It
  is ignored by Git and may be deleted/recreated at any time.
- .chavess/state.sqlite, task projections, indexes, checkpoints, and temporary
  session context are disposable. They must not be the sole home of product
  requirements, agent identities, capabilities, architecture decisions, or
  durable project knowledge.
- Canonical product/architecture context lives in docs/, .napse/, source
  contracts, and reviewed Git history. NAF's persistent memory and agent
  definitions remain owned by NAF, not by Chavess.
- Removing .chavess/ must not remove code, agent identity, agent capabilities,
  product state, or canonical project knowledge.

## Optional local setup

Requirements: Node.js 24 and pnpm 10.33.0.

Run: bash scripts/dev/init-chavess.sh

This installs the vendored tool's dependencies, initializes a local .chavess/
workspace, and runs its audit. It is a convenience, not a repository bootstrap
requirement. Developers can continue with the standard Python, Desktop, Web,
and CI workflows without it.

## NAF adapter

packages/napse-core/src/napse_core/chavess_adapter.py is a narrow optional
bridge to the local CLI. It uses an allowlist, argument arrays, shell=False,
bounded timeouts, and the project-local .chavess/state.sqlite path. It does
not create or define NAF agents. NAF agents that perform software engineering
may choose to use Chavess as a specialized tool; non-engineering agents do not
need it.

## CI and release responsibilities

- GitHub Actions executes repeatable CI/CD jobs.
- Engineering agents and the chosen engineering workflow decide when to invoke
  those jobs, inspect their results, and record the evidence in the canonical
  project record.
- Chavess can orchestrate or record that lifecycle when installed, but is not
  itself the CI/CD executor and is not required for GitHub Actions to run.
- The Chavess harness CI validates the vendored source independently. NAF and
  Desktop workflows remain independent of Chavess availability.

## Upstream update policy

1. A scheduled workflow checks the upstream default-branch commit against the
   pin in tooling/chavess/UPSTREAM.md.
2. A newer upstream commit creates an update candidate only; it is not copied
   automatically into the product branch.
3. Review the upstream diff and provenance. Exclude upstream demo .chavess/
   state, local databases, secrets, and VPS/reverse-tunnel deployment material.
4. Update the vendored source and pin in a dedicated reviewed change.
5. Run Chavess typecheck, tests, build, fixture init/audit, NAF adapter tests,
   and the normal NAF/Desktop gates.
6. Keep the prior source pin and Git history available for rollback.

## NAF mission/task ownership

For this repository, keep the durable definition and the active engineering projection separate:

- `.napse/missions/*.md` owns the canonical mission objective, requirements, boundaries, acceptance criteria, dependencies and durable handoff.
- `.napse/progress.md` and `.napse/context/sources.yaml` own the canonical progress snapshot and source/synchronization checkpoint.
- `.napse/tasks/<LINEAR-ID>.md` is only a 1:1 mirror of a real Linear issue. Never invent a Linear/NAPSE identifier to fill this directory.
- Chavess missions/tasks/runs in its SQLite database and generated `.chavess/tasks/` files are operational projections for the engineering queue. They should reference the canonical `.napse/missions/` document and may be regenerated.
- A completed task leaves the active Chavess queue after its acceptance evidence is captured in the canonical record/PR. Keep the decision and evidence, not a stale active queue item.
- Never commit `.chavess/` or store a requirement, architecture decision, product capability, agent identity or persistent memory exclusively in it.

This separation is intentional: removing Chavess must not remove the NAF sprint specification or the evidence needed to understand what was delivered.

## Task and history retention

- The active task queue should contain only actionable work.
- Completed tasks leave the active queue after acceptance evidence is recorded.
- Preserve durable decisions, acceptance evidence, release notes, and important
  learnings in canonical docs, .napse/, PRs, and Git history.
- Archive completed task records when they provide useful audit context; do not
  keep stale completed tasks in the active queue and do not delete the only copy
  of a decision or its evidence.
