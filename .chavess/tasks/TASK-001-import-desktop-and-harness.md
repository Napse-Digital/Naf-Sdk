# TASK-001 — Import Desktop and initialize Chavess harness

## Owner
Generator

## Objective
Create the first traceable repository-level consolidation slice.

## Files and outputs
- `apps/desktop/**`: snapshot imported from `Napse-Digital/napse-digital-desktop@589358edc82bd53215b51d5a0b3411083d0f20f1`.
- `.gitmodules` and `tooling/chavess`: pin Chavess upstream.
- `.chavess/**`: clean Napse project contract, not Chavess's own progress history.
- Root GitHub Actions workflows: run Desktop checks from `apps/desktop`.

## Gates
- Verify imported file count and source commit.
- Verify gitlink points to the pinned Chavess commit.
- Verify all workflow paths are at repository root.
- Run the Desktop gates and record the actual output.

## Current status
IN PROGRESS. The source copy and Git objects have been prepared; tests and branch commit are pending.
