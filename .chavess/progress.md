# Napse Platform — Chavess Progress

## Current state
- Status: IN_PROGRESS
- Harness source: `tooling/chavess`
- Harness contract: `.chavess/`
- Consolidation branch: `feat/napse-local-platform-consolidation`
- NAF baseline: `627bca9da7c0893a3faaf5adb8a0d0bc0c3092c7`
- Desktop source snapshot: `589358edc82bd53215b51d5a0b3411083d0f20f1`
- Chavess pin: `955bd03810764b572409bf86f80f49c11842c87a`
- Pull request: [#2](https://github.com/Napse-Digital/Naf-Sdk/pull/2)

## Mission
- [ ] MISSION-001: Consolidate NAF and the local Desktop application under Chavess governance.

## Tasks
- [x] TASK-001: Import Desktop snapshot and initialize the harness.
- [x] TASK-002: Add NAF-facing Chavess adapter and initial safety tests.
- [x] TASK-003: Document local-only runtime with opt-in external API egress.
- [x] TASK-004: Python static/unit gates passed in CI; Desktop typecheck, unit tests and build passed in CI.
- [ ] TASK-005: Continue runtime/provider/GitHub integration in vertical slices.
- [x] Ruff format and lint passed after the exact Ruff autofix was inspected and committed as import whitespace cleanup.
- [ ] TASK-005: Continue runtime/provider/GitHub integration in vertical slices.

## Evidence
- Desktop CI passed on commit `159e68c503a059afe9b252ba74bfc819e2d0366f`:
  dependency install, TypeScript typecheck, unit tests and Electron production build.
- Root Python CI ran on commit `54dbd7c97c4bccf2e32b791839d3035d26bb7c2a`.
  Branch gate, repository-map gate, uv workspace sync and Chavess skill choreography
  gate passed. Ruff format check found one formatting issue in the new adapter.
- The adapter formatting issue was corrected in the next commit; Python CI rerun
  is pending. No Python lint, pyright or pytest result is claimed yet.
- Desktop source tree and Chavess submodule pin were verified in the Git tree.
- The original Desktop and Chavess source repositories remain intact.

## Next agent
```yaml
next_agent:
  owner: "Implementation agent"
  branch: "feat/napse-local-platform-consolidation"
  mission: "MISSION-001-local-platform-consolidation"
  scope: "Verify Ruff correction, finish Python gates and proceed to runtime integrations."
  required_gates:
    - "uv run ruff format --check ."
    - "uv run ruff check ."
    - "uv run pyright"
    - "uv run pytest -m \"unit or not integration and not e2e and not contract and not evals\""
    - "pnpm run typecheck (apps/desktop)"
    - "pnpm run test (apps/desktop)"
    - "pnpm run build (apps/desktop)"
  blockers:
    - "Chavess is a private submodule; local initialization requires user GitHub access."
```


## MISSION-002 — Local Coding-Agent Runtimes

- [x] TASK-004 — Runtime adapters, worktree preparation and opt-in graph execution added to the branch.
- [ ] Chavess audit and gates must run from a clean checkout after the vendored harness is installed.
- [ ] Independent review of the approval ID boundary and OS/network isolation gap.
- [ ] Connect the trusted Approval Center, worker streaming/cancellation and Desktop IPC before writable missions are exposed.
