# TASK-002 — NAF-facing Chavess Adapter

## Objective
Expose a narrow, local, allowlisted Chavess CLI adapter from `packages/napse-core`.

## Scope
- Check that the pinned Chavess submodule exists.
- Execute Chavess from the local submodule with an explicit project `--cwd`.
- Use argument arrays, `shell=False`, bounded timeouts and command allowlists.
- Expose initialization, audit, mission/task listing/planning, gates and evaluation.
- Block direct AI/autonomous mode, command overrides and daemon/network flags from this adapter.
- Add unit tests.

## Gates
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run python -m pyright`
- `uv run python -m pytest -q`

## Current status
Implementation and tests are committed as source blobs; execution of gates is still pending a real checkout.
