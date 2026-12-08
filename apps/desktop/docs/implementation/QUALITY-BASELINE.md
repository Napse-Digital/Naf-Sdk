# Quality Baseline — Napse multi-repository SDLC

- **Status:** proposed normative baseline; human review required
- **Audit snapshot:** 2026-12-07
- **Scope:** seven repositories in the Napse-Digital organization
- **Authority:** this document defines the proposed common gates and repository-specific profiles. It does not claim that hooks, CI checks, branch rules or automations have been installed.
- **Change boundary:** documentation only. No product code, workflow, secret, permission, branch protection, Project item or deployment was changed by this baseline.

## 1. Purpose and governing rules

The SDLC needs one quality contract and repository-specific implementations. Consistency means every change is evaluated against explicit gates; it does not mean every repository runs the same commands.

1. The repository's committed toolchain and CI workflow are the source for its executable commands.
2. A documented command is not an implemented gate until it is present in the repository and observed passing in CI.
3. QG0–QG5 are lifecycle gates. A delivery profile changes depth and approval requirements, not the obligation to provide evidence.
4. Existing branch protection, project conventions and deployment boundaries must be inspected before enforcement is activated.
5. A failed, skipped or unavailable check is not a pass. Unknown repository state remains unknown until inspected.
6. CI repeats critical local checks because local hooks can be bypassed.
7. No auto-merge, deployment, permission change or workflow activation is authorized by this document.

## 2. Common quality gates

| Gate | Lifecycle point | Required evidence | Failure behavior |
|---|---|---|---|
| QG0 — Intake | Before an Issue is created | Goal, repository/path ownership, acceptance criteria, dependencies, risk, delivery profile, PR disposition, test plan, environment impact, grants and required human approvals | Keep proposal as preview; do not create the work item |
| QG1 — Pre-commit | Before each commit | Staged-diff whitespace/error check; repository-specific fast formatter/linter/schema checks; secret scan; no unrelated staged files | Block commit; report exact files/findings |
| QG1b — Commit message | Commit creation | Conventional Commit syntax, allowed type, optional scope, bounded subject, valid breaking-change footer and Issue reference where required | Reject commit message |
| QG2 — CI | Push and PR | Frozen dependency install; lint/format; typecheck; unit and relevant contract/integration tests; build; security/dependency checks; commit-message validation | Block readiness/integration; preserve logs and failing job evidence |
| QG3 — Review | Before integration | Independent diff review against acceptance criteria; test evidence; security/data/architecture impact; unresolved findings; review bound to exact head SHA | Request changes or require human decision |
| QG4 — Merge | At integration | Required checks green for current head; valid approvals for same SHA; branch rules satisfied; no unresolved conflict; authorized merge grant | Do not merge |
| QG5 — Post-merge/deploy | After integration or release | Relevant smoke/health checks, release/deployment record, initial monitoring and actionable rollback/recovery path | Mark delivery degraded/failed; invoke the approved recovery path |

**QG1b distinction:** a commit message can be syntactically valid while the code is invalid. QG1b never substitutes for QG1 or QG2.

## 3. Delivery profiles

| Profile | Appropriate use | PR/review policy | Test depth |
|---|---|---|---|
| `rapid` | Low-risk, reversible changes in a repository that explicitly permits a short cycle | PR may be optional only when repository policy and task-level intake allow it; no implicit auto-merge | Fast checks plus directly affected tests; CI remains required |
| `standard` | Default for ordinary engineering work | Short-lived task branch and PR for code changes; independent review | Unit tests, relevant contract tests, typecheck/lint and build; integration tests where the changed boundary requires them |
| `strict` | Security, identity, sensitive data, shared contracts, migrations, production and destructive operations | PR required; human review and explicit approvals | Full applicable suite, security/dependency checks, integration/e2e and deployment validation |

The project/repository selects its allowed profiles. Intake may elevate rigor for a task; it may not silently weaken legal, privacy, security or production constraints. **Recommended default: `standard`.** This does not impose a global trunk-only policy.

## 4. Repository quality matrix

The commands below are the observed baseline commands, not a declaration that all of them are already required on every PR. "Current CI" describes the workflow visible on the default branch at audit time, unless noted.

| Repository | Observed toolchain / current CI | QG2 commands/evidence currently available | Baseline gaps / profile |
|---|---|---|---|
| `napse-digital-desktop` | Electron + React + TypeScript; pnpm 12.24.0; Node 24 in CI; Vitest. CI runs typecheck, unit tests and Electron build. Default-branch PR trigger is limited to `main`; PR #3 changes the candidate architecture branch to validate PRs against intermediate base branches too. | `pnpm install --frozen-lockfile`; `pnpm run typecheck`; `pnpm run test`; `pnpm run build` | No committed pre-commit/commit-msg configuration or dedicated formatter/linter/secret-scan step observed. Standard. |
| `Naf-Sdk` | Python 3.12 workspace managed by uv; Ruff, Pyright, pytest; CI has repository-map and skill-choreography gates, unit/coverage, REST↔MCP contract and Docker Compose integration jobs. | `uv sync --all-packages`; `uv run ruff format --check .`; `uv run ruff check .`; `uv run pyright`; `uv run pytest -m "unit or not integration and not e2e and not contract and not evals" --cov`; `uv run pytest -m contract`; Docker Compose health smoke | No shared pre-commit/commit-msg hook configuration or visible secret-scan job observed. Coverage policy is configured at 80%. Standard; strict for policy/security/runtime changes. |
| `MedCortex` | TypeScript/React/Vite + Node API; pnpm 10.4.1; TypeScript, Vitest, Prettier; PostgreSQL 16 and Docker validation in CI. | `pnpm install --frozen-lockfile`; `pnpm check`; `pnpm check:api`; `pnpm check:contracts`; `pnpm test:api`; `pnpm test:contracts`; `pnpm build:homolog`; API migration/seed, runtime-image and Compose/Nginx validation | Prettier is installed but CI does not currently run a format check; no lint script or shared hooks observed. Project #1 workflow is absent on default branch; PR #6 proposes it. Standard; strict for data, auth, calendar sync and migrations. |
| `napse-foundations` | Repository includes `creative-studio` Next.js app (Node 24); separate asset/tooling paths. CI is path-scoped to `creative-studio/**`. | From `creative-studio`: `npm install --no-audit --no-fund`; `npm run typecheck`; `npm run build` | The current CI does not validate all repository asset/tooling paths; asset-export workflow writes generated derivatives back to main. No shared hooks observed. Standard for app; asset pipelines need their own deterministic validation. |
| `landing-page` | Static HTML/CSS/JS plus Python validation and asset tooling; no package manifest observed. | `python tools/validate-site.py`; `node --check script.js` | No shared hooks or commit-message gate observed. Asset-refinement workflow writes generated files directly to main. Standard for structural changes; generated-asset writes need explicit provenance and validation policy. |
| `ClinicCortex` | Default branch contains only a README and Project #1 automation workflow in the inspected tree; no product source/toolchain or CI quality workflow observed. | No defensible build/test command can be assigned from the inspected repository state. | Quality profile is **unclassified** until the canonical source, stack and deployment boundary are confirmed. Do not invent a CI command. |
| `dr-leonardo-valadao` | Default branch contains README and Project #1 automation workflow; README describes React 19 + Vite 7 + Framer Motion, but source/build manifests were not present in the inspected tree. | No executable build/test command can be confirmed from the default-branch contents. | Quality profile is **unclassified** until source is restored/committed and its actual toolchain is verified. Do not infer a runnable app from README alone. |

### 4.1 Project #1 inclusion automation

A workflow named `.github/workflows/add-to-project.yml` was found on the default branches of six of the seven repositories: Desktop, NAF, ClinicCortex, napse-foundations, landing-page and dr-leonardo-valadao. It was not found on MedCortex's default branch; MedCortex PR #6 proposes adding it.

These workflows react to selected Issue/PR lifecycle events. They are not a complete reconciliation/backfill mechanism and do not prove that all existing items are present in Project #1. The actual Project #1 fields, views, statuses and item inventory remain a separate verification requirement before implementing synchronization/backfill.

## 5. Hook and commit conventions

### 5.1 Common convention

Use Conventional Commits across repositories:

```text
<type>(<scope>)!: <summary>

[optional body]

[optional footer: Closes #123 / BREAKING CHANGE: ...]
```

Allowed types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. Use a scope when it clarifies the affected module. A breaking change uses `!` and explains migration/impact.

### 5.2 Proposed local hook manager

The architecture selects `pre-commit` as the common hook manager, with repository-specific local hooks. Each repository should eventually version its own `.pre-commit-config.yaml`; the hook set must call only tools that are installed and configured for that repository.

- `pre-commit`: staged whitespace/error check, fast formatter/linter on staged files, relevant schema checks, and secret scan.
- `commit-msg`: validate Conventional Commits.
- `pre-push`: optional fast smoke and protected-branch safety check; never a replacement for CI.
- Do not run full integration/e2e suites in the default pre-commit path.
- Hooks are developer feedback, not a security boundary. CI repeats critical checks.
- Emergency bypass requires a reason and an auditable event; do not silently treat bypass as a pass.

**Observed state:** no `.pre-commit-config.yaml`, Husky config or commitlint configuration was found in the seven default-branch trees inspected on 2026-12-07. The hook design is therefore proposed, not installed.

## 6. PR and approval rules

- The PR disposition (`none`, `draft`, `required`, `multi_repo`) is decided during QG0, before Issue creation, then re-evaluated against the actual diff.
- PR checks and review evidence are tied to the exact head SHA. A new head invalidates the previous review/evidence that depended on it.
- The executor cannot be the sole reviewer for its own change.
- Draft status is not approval. Green CI is not architectural approval.
- Merge, production deployment, permission/secret/branch-protection changes and destructive operations remain approval-gated.
- No branch protection, required-check setting, workflow activation or auto-merge behavior is changed by this baseline.

## 7. Rollout order

This is the recommended implementation sequence after the architecture baseline receives human approval:

1. Approve this repository matrix and classify the two repositories whose executable source/toolchain is not yet verifiable.
2. Implement QG1/QG1b hook configuration in a controlled pilot repository; verify bypass and CI parity.
3. Add missing QG2 checks repository by repository, using each repository's actual toolchain and a small diff.
4. Verify Project #1 structure and reconcile its existing items before implementing add-to-project backfill/synchronization.
5. Add QG3/QG4 review and merge enforcement only after checking actual branch protection and required reviewers.
6. Add QG5 post-merge smoke/health checks for repositories with a real deployable runtime.

Do not roll all seven repositories into one unreviewed automation change. Each rollout needs its own intake, acceptance criteria, test evidence and PR disposition.

## 8. Audit limitations

This matrix is based on GitHub-visible default-branch trees, manifests and workflow files inspected on 2026-12-07, plus the candidate Desktop architecture branch. It does not prove local hook installation, actual branch protection, secret scanning outside visible workflows, Project #1 completeness, local uncommitted changes, deployed runtime state or test results not reported by the inspected CI runs. No local repository clone was available for independent execution during this audit.

## 9. Acceptance for this document

- [x] Seven repositories inventoried from GitHub-visible default branches.
- [x] Existing workflow commands and known toolchains recorded where source evidence exists.
- [x] Unknown toolchains explicitly left unclassified rather than inferred.
- [x] QG0–QG5 and delivery profiles specified.
- [x] Existing Project #1 workflow coverage and its limits recorded.
- [x] Proposed hooks distinguished from installed hooks.
- [ ] Human approval of architecture and repository-specific profiles.
- [ ] Runtime implementation of hooks/CI gates (separate work items, not part of this documentation-only change).
