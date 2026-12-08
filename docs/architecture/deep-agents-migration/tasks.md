# Implementation Plan — Deep Agents Adoption

## Branch strategy

- **Branch A:** `refactor/deep-agents-cleanup`, based on `main`. Owns inventory, cleanup, stable runtime boundary, characterization tests and decision records.
- **Branch B:** `feat/deep-agents-runtime`, based on Branch A after its merge. Owns dependency upgrade, adapter, integration and staged migration.
- Do not implement Branch B against the old baseline. If Branch B is created before Branch A merges, merge Branch A into Branch B before runtime implementation.
- No parallel writers in the same worktree. Follow `AGENTS.md` locks and isolated worktree rules.

## Phase 0 — Baseline and governance (Branch A)

- [ ] 1. Freeze the `main` baseline and capture existing behavior.
  - [ ] 1.1 Record the baseline commit, current CI runs, dependency lock versions and active branch divergence.
  - [ ] 1.2 Run local preflight in the actual worktree: `git worktree list`, `git status --short --branch`, and verify no uncommitted work is being overwritten.
  - [ ] 1.3 Capture characterization tests for six deterministic workflow patterns and the NAF coding-agent coordinator.
  - _Requirements: 2.1, 4.1, 12.1, 14.1_

- [ ] 2. Reconcile business and technical ownership.
  - [ ] 2.1 Map every existing Chavess command/capability to retain, translate, replace or retire.
  - [ ] 2.2 Map NAF mission/workflow/execution records, memory, checkpoints, approval, events and outcomes to their current owners.
  - [ ] 2.3 Update ADR-0006's harness decision by adding ADR-0009; retain LangGraph deterministic workflow ownership.
  - [ ] 2.4 Distinguish NAF SDK runtime skills, Napse Core build-time skills and Deep Agents instruction/skill files; map each without conflating permissions.
  - [ ] 2.5 Reconcile canonical Langfuse observability with the current opt-in LangSmith trace adapter; keep EventStore audit independent.
  - [ ] 2.6 Preserve the separate Model Provider Registry and Coding Agent Runtime Registry.
  - _Requirements: 1.1, 1.2, 4.1, 5.2, 6.1, 7.1, 11.1, 11.3, 15.1, 17.1, 17.2, 17.3, 19.1, 19.2_

## Phase 1 — Runtime boundary and cleanup (Branch A)

- [ ] 3. Define the NAF Runtime Contract.
  - [ ] 3.1 Inspect existing worker/API/CLI lifecycle and event contracts before adding new interfaces.
  - [ ] 3.2 Implement only the minimal typed start/resume/interrupt/cancel/status/event boundary required by existing callers.
  - [ ] 3.3 Add contract tests proving no Deep Agents or LangChain implementation types leak into NAF public contracts.
  - _Requirements: 2.1, 2.2, 3.2, 12.1_

- [ ] 4. Separate state and memory ownership.
  - [ ] 4.1 Document NAF execution ID versus LangGraph thread/checkpoint ID mapping.
  - [ ] 4.2 Ensure checkpoint persistence is distinct from NAF MemoryItems and domain records.
  - [ ] 4.3 Define NAF Memory access as the only durable memory path for the first migration.
  - _Requirements: 5.1, 5.2, 6.1, 6.2, 8.2_

- [ ] 5. Establish security and policy boundaries.
  - [ ] 5.1 Trace current approval, write permission, worktree and egress enforcement paths.
  - [ ] 5.2 Define NAF approval as authorization source; runtime interrupt is only pause/resume.
  - [ ] 5.3 Define backend-level filesystem, process and tenant isolation requirements.
  - _Requirements: 7.1, 7.2, 8.1, 8.2, 9.1, 9.2, 9.3, 16.1, 16.2_

- [ ] 6. Prepare evaluation and dependency baseline.
  - [ ] 6.1 Record current NAF dependency graph and characterize imports of LangChain, LangGraph and LangSmith.
  - [ ] 6.2 Create business eval fixtures for document classification and lead intake, plus coding-agent regression cases.
  - [ ] 6.3 Define baseline metrics for correctness, human intervention, recovery, latency and total cost per approved outcome.
  - [ ] 6.4 Create/verify the pilot agent eval manifest, executable cases and versioned baseline under the canonical NAF eval paths.
  - _Requirements: 10.1, 11.2, 11.3, 13.1, 13.2, 14.1, 14.2, 14.3, 18.1, 18.2, 18.3_

- [ ] 7. Complete cleanup and handoff.
  - [ ] 7.1 Remove only dead/duplicated code proven unused by import and test evidence.
  - [ ] 7.2 Do not remove Chavess source or adapter until Branch B capability-equivalence tests pass.
  - [ ] 7.3 Run required NAF gates and merge Branch A before beginning Branch B implementation.
  - _Requirements: 12.2, 13.2, 15.1, 15.2_

## Phase 2 — Deep Agents dependency and adapter (Branch B)

- [ ] 8. Resolve and pin the compatible dependency set.
  - [ ] 8.1 Add `deepagents==0.7.46` to the NAF runtime package and resolve compatible LangChain, LangGraph and LangSmith dependencies.
  - [ ] 8.2 Regenerate `uv.lock`; inspect transitive provider packages, licenses and dependency changes.
  - [ ] 8.3 Run typecheck, unit, integration and CI gates; pin the accepted lockfile.
  - _Requirements: 3.1, 13.1, 13.2_

- [ ] 9. Implement the Deep Agents Adapter.
  - [ ] 9.1 Construct Deep Agents from NAF runtime requests and injected model/tool/backend/checkpointer resolvers.
  - [ ] 9.2 Normalize start, resume, interrupt, cancel, status and event behavior to NAF contracts.
  - [ ] 9.3 Add adapter tests using deterministic fake models/tools; no external credentials.
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 5.1, 12.1_

- [ ] 10. Integrate models, tools and memory.
  - [ ] 10.1 Map approved NAF ModelSettings to explicit LangChain chat model adapters.
  - [ ] 10.2 Expose only authorized NAF skills, connectors and MCP tools.
  - [ ] 10.3 Route retrieval and durable writes through NAF Memory; keep independent Deep Agents memory disabled.
  - [ ] 10.4 Load only reviewed Deep Agents instruction skills from trusted scoped sources; keep permissions and tool authorization in NAF.
  - [ ] 10.5 Keep model-provider resolution separate from local coding-runtime process adapters.
  - _Requirements: 6.1, 6.2, 7.1, 8.1, 10.1, 10.2, 16.1, 16.2, 17.1, 17.2, 17.3, 19.1, 19.2_

- [ ] 11. Integrate checkpoints, approvals and audit.
  - [ ] 11.1 Implement tenant-scoped Postgres checkpointing and NAF execution/thread mapping.
  - [ ] 11.2 Map Deep Agents interrupts to NAF approval records and block resume without approval.
  - [ ] 11.3 Persist normalized lifecycle/tool/policy/error/outcome events in NAF EventStore.
  - [ ] 11.4 Connect the configured Langfuse observability path; keep LangSmith optional and audit independent.
  - _Requirements: 5.1, 5.2, 7.1, 7.2, 8.2, 11.1, 11.2, 11.3_

- [ ] 12. Implement secure execution backend.
  - [ ] 12.1 Start with filesystem-only operation; ensure host shell is not exposed.
  - [ ] 12.2 Implement a local isolated sandbox backend (Docker candidate) with workspace, process, network and resource boundaries.
  - [ ] 12.3 Enable execute only when sandbox security tests pass; otherwise remove/disable the tool.
  - _Requirements: 8.2, 9.1, 9.2, 9.3, 16.2_

## Phase 3 — Staged migration and validation (Branch B)

- [ ] 13. Migrate one representative agentic capability.
  - [ ] 13.1 Select a capability with a bounded business outcome and stable fixture.
  - [ ] 13.2 Run the same case through the existing and Deep Agents adapters with equivalent model, tools, context and policies.
  - [ ] 13.3 Keep deterministic workflow patterns on the existing LangGraph compiler.
  - _Requirements: 1.1, 1.2, 3.1, 4.1, 4.2, 12.1_

- [ ] 14. Run business and technical evaluation.
  - [ ] 14.1 Compare correctness and accepted outcomes on document classification and lead intake fixtures.
  - [ ] 14.2 Measure intervention, recovery, latency and total cost per approved outcome.
  - [ ] 14.3 Run tenant isolation, approval, egress, checkpoint recovery and sandbox security tests.
  - [ ] 14.4 Require the agent eval contract to PASS for the exact commit/configuration before activation.
  - _Requirements: 7.1, 8.1, 8.2, 9.1, 9.2, 9.3, 10.2, 11.1, 11.2, 14.1, 14.2, 14.3, 16.1, 16.2, 18.1, 18.2, 18.3, 19.1, 19.2_

- [ ] 15. Retire duplicated Chavess capabilities selectively.
  - [ ] 15.1 Compare every Chavess capability against the NAF/Deep Agents implementation and regression fixtures.
  - [ ] 15.2 Remove only capabilities marked replace/retire with passing equivalence evidence; preserve any unique Napse engineering controls.
  - _Requirements: 15.1, 15.2_

- [ ] 16. Release, rollback and handoff.
  - [ ] 16.1 Keep adapter selection configurable and verify rollback to the prior runtime.
  - [ ] 16.2 Update runbooks, ADR, progress and source checkpoint with CI/eval evidence.
  - [ ] 16.3 Merge only after all required gates and the per-agent eval contract pass.
  - _Requirements: 2.2, 12.1, 12.2, 13.2, 14.2_

## Definition of done

- Requirements traceability is 100%.
- All required CI gates pass.
- At least one business capability outside coding passes the same acceptance rubric.
- Security, tenant isolation, approval, recovery and local-only evals pass.
- Cost per approved outcome is measured and compared.
- No public NAF contract exposes Deep Agents implementation types.
- Rollback is verified.
- Chavess retirement is evidence-based and selective.
