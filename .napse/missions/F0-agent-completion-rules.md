# Missão F0 — Regra de encerramento multiagente

Assinatura: Codex  
Branch: `codex/agent-completion-rules`  
Lock: `.napse/locks/F0-agent-completion-rules.lock`

## Escopo

- Documentar que todo agente precisa descrever o trabalho do próximo agente ao encerrar.
- Definir o bloco obrigatório `next_agent`.
- Definir que `DONE` exige merge da branch em `main` e push de `main`.
- Aplicar a regra ao fluxo atual de Codex + Claude.

## Gates

- Backend/core: `uv sync --all-packages`, `ruff format --check`, `ruff check`,
  `pyright`, `pytest -q`, `pytest -m contract -q`.
- Frontend: `pnpm -C apps/web lint`, `pnpm -C apps/web build`.
- Git: locks vazios, branch mergeada em `main`, push tentado ou bloqueio registrado.

## Próximo agente esperado

Owner: Claude Code  
Branch: `claude/frontend-control-plane` ou branch derivada de `main`  
Missão: continuar control plane visual após baseline landing/login  
Escopo: dashboards internos, integração com contratos `apps/api`/`apps/mcp` e estados de UX  
Bloqueios: remote Git ausente nesta sessão até configuração de `origin`
