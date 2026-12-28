# F0-control-plane-workflows-readmodel

## Summary

Expose the canonical control-plane read model for workflow definitions so the
future `/workflows` page, CLI and MCP can consume `WorkflowDefinition` directly.
This mission is pattern-driven: graph topology is derived from
`WorkflowPattern`, not from persisted edges.

## Scope

- Promote the current private workflow definitions catalog to
  `list_control_plane_workflows()`.
- Reuse `WorkflowDefinition`, `WorkflowPattern`, `WorkflowStep` and
  `WorkflowStepKind` from `naf_sdk.contracts`.
- Add REST `GET /v1/workflows` with `operation_id="list_workflows"` returning
  `{ "workflows": [WorkflowDefinition] }`.
- Add MCP descriptor `napse_list_workflows` with `operation_id="list_workflows"`
  on surface `plataforma`.
- Add CLI `naf workflows list` with the `NAPSE` banner.
- Add unit/contract tests for deterministic catalog output, API/MCP operation ID
  alignment, CLI listing and pattern/step enum validity.

## Out of Scope

- No frontend changes.
- No new stack or real persistence.
- No workflow runner, execution API, streaming, auth real or concrete adapters.
- No `edges`, DAG or graph field in `WorkflowDefinition`.

## Gates

- `uv sync --all-packages`
- `uv run ruff format --check .`
- `uv run ruff check .`
- `uv run pyright`
- `uv run pytest -q`
- `uv run pytest -m contract -q`
- `tools/ci/check_skill_choreography.py` with `CI_CHANGED_FILES`

## Handoff Target

Claude can replace the `/workflows` mock with `GET /v1/workflows` after this
mission lands. The frontend must derive canvas topology from `pattern` and
render `steps` as the node list.
