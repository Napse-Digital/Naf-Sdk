# `napse-core`

Capacidades internas de Harness/NOF construídas sobre o NAF SDK. Exposto por `apps/mcp` apenas na superfície **interna**.

## Conteúdo (à medida que materializar)

- `harness/` — montagem de testes/avaliação, runner de evals, baselines.
- `missions/` — modelo de missão, gates, ciclo de vida.
- `tasks/` — modelo de task, lock, single-writer, ligação Linear ↔ branch ↔ commits.
- `state_sync/` — Notion ↔ Linear ↔ código (bidirecional, bloqueia em conflito, evento de auditoria).
- `checkpoint/` — cache checkpoint obrigatório ao final de toda sessão; registra progresso, fontes e aprendizados aplicáveis em `.napse/`.
- `skills/` — implementação das skills build-time do Napse Core (`/grill-me`, `/to-prd`, `/to-issues`, `/tdd`, `/state-sync`, …).
- `notion_service/` — adapter interno com credencial de serviço para execução headless (já que o MCP hospedado do Notion exige OAuth humano).

## Status

🚧 Esqueleto criado na Missão 0. Implementação a partir da F2 (Harness on antes do código de agentes).

O cache checkpoint é uma invariante do framework. CLI e frontend futuramente
exibirão esse estado ao usuário, mas não substituem a persistência operacional
portátil em `.napse/`.

## Upstream Chavess

O Chavess fornece a engine/control plane upstream do Harness. O Napse Core
encapsula essa engine por um adapter e expõe exclusivamente contratos Napse,
usando `.napse/` como única nomenclatura portátil e `apps/mcp:interna` como
superfície MCP. Nenhum nome ou contrato interno do upstream deve vazar.

O adapter ainda precisa ser materializado em NAPSE-30.

## Evals

Todo agente precisa de manifesto, casos, baseline e PASS antes de ativação ou
release. O Evaluator é independente do Generator e não corrige o próprio achado.

## Papéis de auto-construção

`napse_core.roles` define o contrato inicial para Planner, Generator, Evaluator
e Fixer. Todos exigem eval, checkpoint e aprovação para ações sensíveis; Planner
e Evaluator não escrevem arquivos.
