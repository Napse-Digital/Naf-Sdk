# Context Summary — Claude Memory System

Data local: 2026-06-07  
Objetivo: reduzir contexto para a proxima execucao do Claude sem depender do
historico completo da conversa.

## Estado canonico

- Repo canonico: `C:/Users/Usuário/Desktop/naf sdk`
- Branch principal: `main`
- Worktree Claude ativo: `C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web`
- Branch Claude ativa: `claude/frontend-coding-agent-console`
- Pasta `C:/Users/Usuário/Desktop/napse/napse agents` e lixo operacional reutilizavel.
- CORTEXos sera construido ali/fora do repo como projeto paralelo sob o kernel.

## Decisoes recentes

- Cada agente atualiza a propria task no Notion e no Linear quando as tools
  estiverem callable.
- Codex cria a proxima missao do Claude; Claude devolve a proxima missao do
  Codex no handoff.
- Notion e Linear entram no sistema como MCPs/tools externos conectados, nao
  como dependencias internas do kernel.
- Dentro deste repo usar `Napse Core Coordinator`, `Coding Coordinator`,
  `NAF Memory`, `Graphify` e `ContextPack`.
- Reservar `MemoryCortex`, `AgentCortex` e demais nomes `Cortex*` para o
  CortexOS, fora do NAF SDK.

## Entregue pelo Codex em F2

- LangGraph local-first do Coding Coordinator em `packages/core`.
- Wrapper do worker em `apps/worker`.
- Graphify local.
- NAF Memory com:
  - `PostgresMemoryStore` + migration `0002_memory_items`.
  - `QdrantMemoryStore` via HTTP.
  - `InMemorySessionCache` como Redis-shaped fallback.
  - `InMemoryGraphMemoryAdapter`/Graphify como fallback antes do Neo4j.
- Context pack governado.
- Memoria episodica sumarizada.
- Validacao da memoria ativa removendo missoes/tasks finalizadas antes do retrieval.
- CLI para understand, graphify, memory, mission, eval e policy.

## Lacunas para Claude

- Redis concreto ainda nao implementado.
- Neo4j concreto ainda nao implementado.
- Postgres/Qdrant existem, mas precisam de wiring por config/env no runtime/worker.
- REST/MCP para itens de memoria, context packs, episodios e validation reports
  ainda nao estao completos.
- `packages/napse-core` nao possui implementacao das skills de contexto/memoria;
  por enquanto e catalogo/roles. A API executavel esta em `packages/core`.

## Coerencia de ordem

O pedido atual e coerente se tratado como `NAF Memory production wiring` para o
kernel. Nao e coerente tratar como fechamento de `MemoryCortex`/`AgentCortex`,
porque NAPSE-14/15 pertencem ao projeto CortexOS Kernel e continuam Backlog.

As issues NAPSE-26/27/30 tambem continuam Backlog apesar de haver slices em
`main`; Claude deve registrar explicitamente o recorte antes de codar e atualizar
a propria task no Linear/Notion ao finalizar.

## Proxima missao

Ver `.napse/missions/handoffs/F2-claude-memory-system.md`.
