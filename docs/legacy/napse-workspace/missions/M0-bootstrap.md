# Missão 0 — Contexto, Prompt e Harness

**Status**: ✅ completa (2026-06-04). Push pendente apenas.
**Owner**: bootstrap session (Claude Code, sessão única)
**Linear**: rastreada via `NAF SDK — MVP` (projeto criado em M0.11); commits cross-linkam para issues quando aplicável.

## Objetivo

Preparar o repositório `naf-sdk` para receber as missões F0–F8 com:

- Contrato `.napse/` portátil.
- Prompt mestre compartilhado entre Claude Code e Codex.
- Skeleton de monorepo (packages, apps, agents, tests, infra, docs).
- Toolchain Python 3.12 + uv + CI básico.
- MCPs Notion + Linear registrados em ambos os clientes.

## Critério de pronto

- [x] `.napse/` populado com config, sources, contexto destilado e LEARNINGS inicial.
- [x] `AGENTS.md` e `CLAUDE.md` redirecionam para `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.
- [x] Prompt mestre cobre hierarquia, fronteiras, coreografia, protocolo, regra de não codar antes da aprovação, cut do MVP, gates.
- [x] Skeleton do monorepo com pyproject por pacote e workspace uv com lockfile.
- [x] CI configurado para rodar Ruff + Pyright + pytest em PRs.
- [x] MCPs Notion e Linear configurados em Claude Code (.mcp.json) e Codex (~/.codex/config.toml).
- [x] Linear reconciliado (NAPSE-26 a NAPSE-34 criadas; comentários em NAPSE-9, 13, 16, 18, 19).
- [x] Commit "feat(m0): bootstrap NAF SDK monorepo" (`83dd1b3`).
- [ ] Push (aguarda autorização explícita do humano + criação do repo remoto).

## Gates

- Ruff format/check passam vazios.
- Pyright passa em modo `basic` no skeleton.
- Workflow CI verde no primeiro push.

## Próxima missão

F0 — Bootstrap funcional (FastAPI + LangGraph + Docker compose com Postgres + Redis + `/health` `/ready`).
