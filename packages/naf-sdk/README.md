# `naf-sdk`

Motor agnóstico de transporte. Contratos, runtime LangGraph, camada operacional e SDK skills.

## Conteúdo (à medida que materializar)

- `contracts/` — Pydantic models para Agent, Workflow, Step, ToolConnector, MemoryItem, Event e EvalManifest.
- `runtime/` — graph executor sobre LangGraph, incluindo os 6 dynamic workflow patterns determinísticos.
- `operational/` — políticas, retenção, fallback de negócio.
- `skills/` — MemorySkill, ContextSkill, SearchSkill, ToolingSkill (inclui outbound MCP), AuditSkill, PolicySkill. SchedulerSkill **adiado**.

## Princípios

- Determinístico no runtime; diferenciação na camada operacional.
- LLM trocável via OpenRouter.
- Persistência nos 4 stores (Postgres + Redis + Qdrant + Neo4j) desde o início.

## Status

🚧 F0 em andamento. Já existem health/ready, echo graph mínimo, contratos
públicos iniciais e 6 builders LangGraph determinísticos. LLM/OpenRouter,
persistência, tool dispatch real e SDK skills entram nos próximos slices.
