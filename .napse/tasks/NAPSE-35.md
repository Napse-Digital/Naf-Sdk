# NAPSE-35 — NAF CLI

**Status**: backlog
**Linear**: https://linear.app/gabrielchaves/issue/NAPSE-35/naf-cli-control-plane-via-terminal-identidade-napse-em
**Projeto**: NAF SDK — MVP

## Objetivo

Construir a CLI oficial do NAF SDK como control plane via terminal sobre os
contratos canônicos de `naf-api`/`naf-mcp`.

## Decisões travadas

- Sem lógica de orquestração paralela.
- Configuração genérica e tenant-aware de tools/conectores.
- Sem implementação de WhatsApp/Evolution nesta task.
- Identidade inicial exibe `NAPSE` desenhado com caracteres `@`.
- Implementação após estabilização dos contratos REST ↔ MCP.

## Dependências

- NAPSE-13 — adapters concretos posteriores.
- NAPSE-27 — contratos REST ↔ MCP versionados.
- NAPSE-29 — superfície canônica `naf-mcp`.
- NAPSE-31 — ToolingSkill outbound MCP.
- NAPSE-34 — frontend como control plane complementar.

## Cache checkpoint

Ao final de toda sessão desta task, atualizar `progress.md`, `sources.yaml` e,
quando aplicável, `LEARNINGS.md` e contextos.
