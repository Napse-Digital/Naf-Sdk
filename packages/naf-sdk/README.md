# `naf-sdk`

Motor agnóstico de transporte. Contratos, runtime LangGraph, camada operacional e SDK skills.

## Conteúdo (à medida que materializar)

- `contracts/` — Pydantic models para Agent, Session, Message, Workflow, Step, Skill, MemoryItem, ToolCall, Event.
- `runtime/` — graph executor sobre LangGraph, tool dispatch, retries técnicos.
- `operational/` — políticas, retenção, fallback de negócio.
- `skills/` — MemorySkill, ContextSkill, SearchSkill, ToolingSkill (inclui outbound MCP), AuditSkill, PolicySkill. SchedulerSkill **adiado**.

## Princípios

- Determinístico no runtime; diferenciação na camada operacional.
- LLM trocável via OpenRouter.
- Persistência nos 4 stores (Postgres + Redis + Qdrant + Neo4j) desde o início.

## Status

🚧 Esqueleto criado na Missão 0. Implementação a partir da F0.
