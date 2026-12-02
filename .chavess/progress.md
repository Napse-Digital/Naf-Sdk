# Napse Platform — Chavess Progress

## Current state
- Status: IN_PROGRESS
- Harness source: `tooling/chavess`
- Harness contract: `.chavess/`
- Consolidation branch: `feat/napse-local-platform-consolidation`
- NAF baseline: `627bca9da7c0893a3faaf5adb8a0d0bc0c3092c7`
- Desktop source snapshot: `589358edc82bd53215b51d5a0b3411083d0f20f1`
- Chavess pin: `955bd03810764b572409bf86f80f49c11842c87a`

## Mission
- [ ] MISSION-001: Consolidate NAF and the local Desktop application under Chavess governance.

## Tasks
- [ ] TASK-001: Import Desktop snapshot and initialize the harness; validation pending.
- [ ] TASK-002: Implement and test the NAF-facing Chavess adapter.
- [ ] TASK-003: Document and enforce local-only runtime with opt-in external API egress.
- [ ] TASK-004: Run consolidated Python and Electron checks; record remaining migration gaps.
- [ ] TASK-005: Continue runtime/provider/GitHub integration in vertical slices.

## Evidence
The Desktop tree has been copied under `apps/desktop` from the exact source commit above. The original source repository remains untouched. CI workflows were relocated to the root workflow directory and adapted to execute inside `apps/desktop`.

Chavess is pinned as a Git submodule at `tooling/chavess`; the Napse-specific `.chavess/` contract is initialized with no Chavess demo task history. The upstream source remains separate and versioned.

No test result is claimed by this checkpoint. Validation must run from a real checkout with submodules initialized.
