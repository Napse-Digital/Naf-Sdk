# NAF SDK — legacy project state cache

Snapshot verified: 2026-12-28
Repository: Napse-Digital/Naf-Sdk
Branch checked: codex/backend-cli-mcp-ci-memory
Baseline: 57c8a4547d4479628b6c4e2c436dc775b7473eda

## Status

This repository is a legacy implementation reference, not the destination architecture for the current Napse agent foundation. The active technical foundation is Napse-Digital/napse-agent-framework; engineering lifecycle and control belong to ALDC.

## Cache boundaries

- context/product.md and context/architecture.md are historic derived summaries from the old Notion/Linear baseline.
- tasks/ and memory/ are local implementation continuity only.
- historical decisions, missions, policies, eval definitions and old config are preserved under docs/legacy/napse-workspace/.
- original bootstrap scripts are preserved in the legacy archive; supported cache initialization scripts now live in scripts/bootstrap/.

## Rule

Do not copy the old SDK architecture wholesale into current NAF/ALDC. Reconcile every reusable idea with current contracts, implementation and tests.
