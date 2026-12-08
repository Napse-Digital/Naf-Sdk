# `packages/core` — NAF Core

Motor agnóstico de transporte: contratos, memória, execução de workflows e skills.

## Componentes

- `contracts/`: modelos Pydantic para Agent, Workflow, Step, MemoryItem, Event, ToolConnector, ModelSettings e RetrievalConfig.
- `memory/`: MemoryStore relacional, context packs, providers de embeddings e busca híbrida.
- `skills/`: registry, contratos, invoker e Context, Memory, Search, Policy, Audit e Tooling Skills.
- `runtime/patterns.py`: seis builders LangGraph determinísticos.
- `runtime/compiler.py`: WorkflowCompiler pattern-driven que delega aos seis builders e recebe adapters por injeção.
- `runtime/coding_agent/`: grafo especializado para coding agents; não equivale ao runtime genérico de agentes de negócio.
- `observability/`: EventStore e abstração de tracing; provider padrão Noop e LangSmith opt-in.

## Fronteiras

- NAF Core não implementa regras de produto/vertical.
- Napse Core é processo/harness build-time, fora deste pacote.
- Chavess é toolkit opcional de engenharia, não runtime genérico.
- Providers, conectores e MCP são adapters; credenciais não entram nos contratos.

## Estado

F4.1 e F4.2 estão integradas. Em F4.3, RetrievalConfig (Task 3.1) e WorkflowCompiler (Task 3.2) estão integrados à `main`. Tasks 3.3 (lifecycle de WorkflowRun/StepRun) e 3.4 (fixtures/DI determinístico) permanecem pendentes.

## Limites conhecidos

- Não há router LLM geral/OpenRouter comprovadamente implementado neste pacote.
- A API ainda não oferece auth completa nem operações gerais de escrita/executar agentes.
- O servidor MCP real ainda não está ligado; `apps/mcp` mantém descritores e paridade de contratos.
- Langfuse está no Compose, mas a integração de tracing do NAF não foi comprovada; providers encontrados são Noop e LangSmith opt-in.
- Evals têm manifests e casos iniciais, mas um runner geral que bloqueie todas as ativações ainda não está comprovado.

Consulte `docs/architecture/NAF-TECHNICAL-SPEC-RECONCILED-2026-12-08.md` para estado por camada e gates pendentes.
