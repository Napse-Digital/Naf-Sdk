# ADR-0008: Ownership Codex/Claude e nomenclatura kernel

- **Status**: accepted
- **Data**: 2026-06-07
- **Decisores**: Codex, humano
- **Linear**: NAPSE-15, NAPSE-30, NAPSE-34

## Contexto

Issues antigas usam nomes `AgentCortex`, `MemoryCortex` e `Cortex Runtime` para
trabalho que agora pertence ao kernel NAF. O usuário definiu que CortexOS é
projeto paralelo construído sobre o kernel.

## Decisão

Dentro deste repo, usar:

- `NAF Kernel` para a fundação.
- `NAF Runtime` para LangGraph.
- `NAF Memory` para Postgres, Redis/cache, Qdrant e Neo4j/graph.
- `Graphify` para repo/task/mission → grafo de contexto e impacto.
- `Napse Core Coordinator` para coordenação build-time Codex/Claude.

Reservar `AgentCortex`, `MemoryCortex`, `FlowCortex` e `ContextCortex` ao
CortexOS.

Ownership:

- Codex altera backend, API, CLI, MCP, worker, memória, policies, evals,
  conectores, docs técnicos e `.napse`.
- Claude altera frontend/control plane visual.
- Codex cria a missão do Claude; Claude devolve a próxima missão Codex por
  handoff.
- Cada agente atualiza a própria task no Notion e no Linear quando as tools
  estiverem callable, registrando escopo, branch, gates, arquivos tocados e
  bloqueios. Um agente não atualiza a task do outro; quando citar entrega do
  par, credita o autor e deixa o owner validar/atualizar sua própria task.

## Consequências

O código do kernel evita nomes product-facing do CortexOS e mantém a operação
multiagente rastreável.

## Alternativas consideradas

- Reusar `AgentCortex` no kernel: rejeitado por confundir produto paralelo com
  fundação.

