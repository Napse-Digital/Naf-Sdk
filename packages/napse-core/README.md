# `napse-core`

Capacidades internas de Harness/NOF construídas sobre o NAF SDK. Exposto pelo `naf-mcp` apenas na superfície **interna**.

## Conteúdo (à medida que materializar)

- `harness/` — montagem de testes/avaliação, runner de evals, baselines.
- `missions/` — modelo de missão, gates, ciclo de vida.
- `tasks/` — modelo de task, lock, single-writer, ligação Linear ↔ branch ↔ commits.
- `state_sync/` — Notion ↔ Linear ↔ código (bidirecional, bloqueia em conflito, evento de auditoria).
- `skills/` — implementação das skills build-time do Napse Core (`/grill-me`, `/to-prd`, `/to-issues`, `/tdd`, `/state-sync`, …).
- `notion_service/` — adapter interno com credencial de serviço para execução headless (já que o MCP hospedado do Notion exige OAuth humano).

## Status

🚧 Esqueleto criado na Missão 0. Implementação a partir da F2 (Harness on antes do código de agentes).
