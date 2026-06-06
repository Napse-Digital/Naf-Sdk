# `packages/core` (`naf-sdk`)

Motor agnóstico de transporte. Contratos, runtime LangGraph, camada operacional e SDK skills.

## Conteúdo (à medida que materializar)

- `contracts/` — Pydantic models para Agent, Workflow, Step, ToolConnector, MemoryItem, Event e EvalManifest.
- `memory/` — interfaces e serviço vendor-neutral para Postgres, Redis, Qdrant e Neo4j.
- `observability/` — `TraceProvider` vendor-neutral para Langfuse/LangSmith futuros.
- `runtime/` — graph executor sobre LangGraph, incluindo os 6 dynamic workflow patterns determinísticos.
- `operational/` — políticas, retenção, fallback de negócio.
- `skills/` — MemorySkill, ContextSkill, SearchSkill, ToolingSkill (inclui outbound MCP), AuditSkill, PolicySkill. SchedulerSkill **adiado**.

## Princípios

- Determinístico no runtime; diferenciação na camada operacional.
- LLM trocável via OpenRouter.
- Persistência nos 4 stores (Postgres + Redis + Qdrant + Neo4j) desde o início.

## Status

🚧 F0 em andamento. Já existem health/ready, echo graph mínimo, contratos
públicos iniciais, 6 builders LangGraph determinísticos, interfaces de memória
e trace provider neutro. LLM/OpenRouter, adapters reais, tool dispatch real e
SDK skills entram nos próximos slices.
