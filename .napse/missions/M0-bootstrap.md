# Missão 0 — Contexto, Prompt e Harness

**Status**: in_progress (2026-06-04)
**Owner**: bootstrap session
**Linear**: a criar (não existe issue M0 dedicada)

## Objetivo

Preparar o repositório `naf-sdk` para receber as missões F0–F8 com:

- Contrato `.napse/` portátil.
- Prompt mestre compartilhado entre Claude Code e Codex.
- Skeleton de monorepo (packages, apps, agents, tests, infra, docs).
- Toolchain Python 3.12 + uv + CI básico.
- MCPs Notion + Linear registrados em ambos os clientes.

## Critério de pronto

- [ ] `.napse/` populado com config, sources, contexto destilado e LEARNINGS inicial.
- [ ] `AGENTS.md` e `CLAUDE.md` redirecionam para `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.
- [ ] Prompt mestre cobre hierarquia, fronteiras, coreografia, protocolo, regra de não codar antes da aprovação, cut do MVP, gates.
- [ ] Skeleton do monorepo com pyproject por pacote e workspace uv com lockfile.
- [ ] CI roda Ruff + Pyright + pytest em PRs.
- [ ] MCPs Notion e Linear funcionais em Claude Code e Codex.
- [ ] Linear reconciliado (issues novas para F4/F7/F8 + naf-mcp + napse-core + outbound MCP + KM Agent + CI/CD; ajustes em NAPSE-13/16/18/19).
- [ ] Commit "feat(m0): bootstrap NAF SDK monorepo".

## Gates

- Ruff format/check passam vazios.
- Pyright passa em modo `basic` no skeleton.
- Workflow CI verde no primeiro push.

## Próxima missão

F0 — Bootstrap funcional (FastAPI + LangGraph + Docker compose com Postgres + Redis + `/health` `/ready`).
