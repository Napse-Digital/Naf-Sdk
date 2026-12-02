# MISSION-001 — Local Platform Consolidation

## Objective
Unify NAF SDK and Napse Digital Desktop in one repository while preserving NAF as a general local agent framework, Desktop as the local control plane, and Chavess as the mandatory engineering harness/toolkit.

## Scope
- Import the current Desktop source snapshot under `apps/desktop`.
- Pin Chavess under `tooling/chavess` and initialize the clean project contract under `.chavess/`.
- Add a tested NAF-facing Chavess adapter.
- Document local-only execution, local persistence and explicit external API egress.
- Establish root CI/release workflows for the nested Desktop app.

## Definition of Done
- [ ] Source Desktop files are preserved with traceable origin commit.
- [ ] Chavess submodule is pinned and `.chavess/` is initialized without copying Chavess-specific task history.
- [ ] Adapter unit tests and Python gates pass.
- [ ] Desktop typecheck, unit tests and production build pass.
- [ ] External services are documented as optional outbound connections, not remote Napse execution.
- [ ] Remaining feature gaps are documented honestly.
