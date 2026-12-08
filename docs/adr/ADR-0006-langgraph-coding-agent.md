# ADR-0006: Coding agent LangGraph local-first

- **Status**: accepted for LangGraph orchestration; harness choice partially superseded by ADR-0009
- **Data**: 2026-06-07
- **Decisores**: Codex, humano
- **Linear**: NAPSE-30, NAPSE-15

## Contexto

O NAF precisa do primeiro agente de codificação para entender missões, montar
contexto, recuperar memória e rotear trabalho entre Codex e Claude. O repo já
usa Python 3.12, uv e LangGraph em `packages/core`; o frontend Next/pnpm é uma
superfície separada de Claude.

## Decisão

Implementar o agente como `Napse Core Coordinator` sobre LangGraph Python,
local-first, com grafo em `packages/core/src/naf_sdk/runtime/coding_agent` e
wrapper de execução em `apps/worker`.

## Consequências

- Não há implementação TypeScript do agente.
- `apps/web` continua fora do escopo Codex.
- O grafo é testável localmente e pode virar base de CI/CD.
- Workers externos reais ficam para slices posteriores; Claude é stub/handoff.

## Alternativas consideradas

- LangGraph JS/TS: descartado porque o runtime e worker do kernel já são Python.
- Deep Agents: adiado; o MVP precisa de controle explícito de nós/estado.



## Supersession note — 2026-12-08

ADR-0009 adopts Deep Agents as the standard NAF agent harness. This supersedes the earlier decision to defer Deep Agents and the assumption that the NAF coding-agent loop must own all general-purpose harness mechanics. LangGraph remains the execution runtime for deterministic NAF workflows and may continue to coordinate NAF-specific pre/post execution policy, memory, approval and evaluation. The coding-agent graph must be reconciled against the new runtime boundary before implementation changes.
