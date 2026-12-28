# NAPSE-30 — napse-core: Harness, missões, tasks, gates e state-sync

**Status local**: planejada
**Linear**: NAPSE-30

## Decisão

Napse Core é o Harness próprio da Napse e encapsula o Chavess como engine/control
plane upstream. `.napse/` é a única nomenclatura e contrato portátil exposto.

## Upstream Chavess verificado em 2026-06-04

- Chavess passa typecheck e 16 testes.
- Engine possui papéis separados, missões, tasks, gates, memória e MCP.
- O audit atual ainda não reconhece nativamente Python/uv/`pyproject.toml` ou
  o contrato `.napse/`.

## Critérios de aceite

- [ ] Adapter Napse Core encapsula a engine Chavess.
- [ ] Adapter detecta Python 3.12, uv, pyproject, testes e GitHub Actions.
- [ ] Adapter traduz toda persistência e operação para `.napse/`.
- [ ] Nenhuma nomenclatura ou contrato interno do upstream é exposto.
- [ ] `naf-mcp:interna` expõe audit, missions, tasks, gates, evals e checkpoint.
- [ ] Todo agente exige manifesto, casos, baseline e PASS.
- [ ] Checkpoint de fim de sessão atualiza cache e memória aplicável.
- [ ] Testes de contrato provam que CLI/frontend/MCP usam os mesmos contratos.
