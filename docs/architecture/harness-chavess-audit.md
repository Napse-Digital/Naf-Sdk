# Auditoria — Harness Napse Core sobre upstream Chavess

Data: 2026-06-04

## Veredicto

**Upstream saudável; adapter Napse Core ainda precisa ser materializado.**

O Chavess fornece a engine/control plane upstream do Harness Engineering. O
Napse Core deve encapsular essa engine por um adapter e expor exclusivamente
contratos Napse. `.napse/` é a única nomenclatura portátil visível no NAF SDK;
detalhes internos do upstream não podem vazar.

## Evidências executadas

| Comando | Resultado |
|---|---|
| `pnpm typecheck` no Chavess | PASS |
| `pnpm test` no Chavess | PASS — 7 arquivos, 16 testes |
| `pnpm chavess audit --cwd "<naf-sdk>"` | stack `unknown`; adapter ainda ausente |
| `pnpm chavess mission list --cwd "<naf-sdk>"` | projeto ainda não registrado pelo adapter |
| `pnpm chavess task list --cwd "<naf-sdk>"` | projeto ainda não registrado pelo adapter |

## Decisão arquitetural

- Chavess é upstream técnico da engine/control plane do Harness.
- Napse Core possui o adapter e as políticas específicas da Napse.
- `.napse/` é a única nomenclatura e contrato portátil exposto.
- Contratos e nomes internos do upstream ficam encapsulados.
- Expor o Harness pela superfície interna de `apps/mcp`.

## Lacunas do adapter

1. Adaptar auditoria para Python, uv, `pyproject.toml` e gates do NAF SDK.
2. Traduzir operações e persistência para `.napse/{missions,tasks,progress,memory,evals}`.
3. Tornar eval por agente e checkpoint de sessão operações de primeira classe.
4. Expor audit, missions, tasks, gates, evals e checkpoint por MCP.
5. Preservar separação Planner → Generator → Evaluator → Fixer.
