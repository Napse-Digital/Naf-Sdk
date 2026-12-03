# NAF SDK — Repository Map

Atualizado em 2026-12-03, após a consolidação da plataforma local. Este mapa e um índice operacional resumido, não uma
listagem completa de arquivos. Para inventário exato, use `git ls-files`.

## Raiz

- `AGENTS.md`, `CLAUDE.md`: contratos operacionais dos agentes.
- `docs/prompts/NAF_SDK_MASTER_PROMPT.md`: fonte canônica local para agentes.
- `.gitignore`: ignora secrets, env examples e cache gerado em `.napse/`.
- `pyproject.toml`, `uv.lock`: workspace Python/uv.

## `.napse/`

- `.napse/config.yaml`: contrato operacional local.
- `.napse/progress.md`: snapshot atual; não deve voltar a ser diário acumulado.
- `.napse/context/product.md`: síntese de produto.
- `.napse/context/architecture.md`: síntese de arquitetura.
- `.napse/context/sources.yaml`: índice vivo de fontes Notion/Linear/local.
- `.napse/context/context-summary-claude-memory-system.md`: resumo compacto para a próxima missão Claude.
- `.napse/missions/handoffs/F2-claude-memory-system.md`: missão detalhada para Claude implementar memória.
- `.napse/missions/*.md`: missões históricas e contratos canônicos de execução; F4 está decomposta em F4.1–F4.5.
- `.napse/missions/mission-001-coding-agent.yaml`: missão smoke usada como gate local quando tocar worker/grafo/memória.
- `.napse/policies/*.yaml`: políticas de escopo, retrieval, frescor e confiança.
- `.napse/evals/*.yaml`: evals smoke/policy do Coding Coordinator.
- `.napse/evals/agents/knowledge-management.yaml`: manifesto bloqueado do agente knowledge-management.
- `.napse/memory/LEARNINGS.md`: aprendizados persistentes.

Cache gerado e ignorado:

- `.napse/context/repo-graph.json`
- `.napse/context/repo-understanding.json`
- `.napse/context/context-packs/*.json`
- `.napse/memory/episodes/*.json`
- `.napse/memory/manifests/*.json`
- `.napse/memory/quarantine/*`

## Apps

- `apps/api`: FastAPI, endpoints `/health`, `/ready` e rotas de contratos/read models.
- `apps/mcp`: descritores MCP derivados de contratos/API; não deve criar shape paralelo.
- `apps/worker`: wrappers de grafos executáveis, incluindo Coding Coordinator.
- `apps/web`: control plane Next.js/Napse-facing; frontend não carrega lógica central do framework.
- `apps/desktop`: aplicação local Electron + React/TypeScript; control plane desktop com IPC isolado entre main/preload/renderer.

## Packages

- `packages/core`: contratos, runtime LangGraph, control plane read models, memória F2/F3, Graphify, Coding Coordinator, adapters de execução local Codex CLI/Claude Code e contratos base/validação estrita, registry injetável, contexto de execução, resultados/erros, invoker com policy hooks e `skills/context_skill.py` (ContextSkill sobre ContextPack/MemoryStore com providers injetados) e `skills/memory_skill.py` (MemorySkill sobre MemoryStore/hybrid_search e BaseCheckpointSaver injetado) e `skills/search_skill.py` (SearchSkill sobre hybrid_search e egress externo autorizado) e `skills/policy_skill.py` (PolicySkill sobre policies NAF e configuração injetada) e `skills/audit_skill.py` (AuditSkill sobre EventStore relacional e LangSmith opt-in) e `skills/tooling_skill.py` (ToolingSkill sobre specs JSON locais, connector catalog e adapters in-process) em `naf_sdk.skills`; `contracts/models.py` define `RetrievalConfig`/filtros/estratégias tipadas em `WorkflowDefinition`, e `memory/search.py` resolve IDs lógicos para adapters de retrieval injetados; `observability/events.py` fornece EventStore/PostgresEventStore.
- `packages/core/src/naf_sdk/runtime/compiler.py`: `WorkflowCompiler` valida roles de `WorkflowStepKind`, resolve adapters injetados e compila `WorkflowPattern` reutilizando exclusivamente os seis builders de `runtime/patterns.py`.
- `packages/cli`: CLI operacional `naf`.
- `packages/connectors`: registry e adapters concretos, incluindo Qdrant.
- `packages/napse-core`: harness build-time e adapter opcional para Chavess; não é runtime NAF nem dependência universal dos agentes.
- `packages/shared`: pacote compartilhado mínimo.

## Infra

- `infra/compose`: Docker Compose local para Postgres, Redis, Qdrant, Neo4j, ClickHouse, S3 compatível (SILO) e Langfuse; `minio-init` prepara o bucket antes do Langfuse.
- `infra/docker`: Dockerfiles da API/worker.
- `infra/migrations`: Alembic, incluindo `0002_memory_items.py` e `0004_audit_events.py`.
- `infra/ci`: documentação de CI.

## Tooling e workspace local

- `tooling/chavess`: snapshot vendorizado do upstream Chavess, fixado por commit e com proveniência em `UPSTREAM.md`; uso opcional restrito a engenharia de software.
- `.chavess/`: workspace/contrato local descartável do harness; ignorado pelo Git. Conhecimento e regras duráveis continuam em `.napse/`, docs e código versionado.

## Docs

- `docs/adr`: decisões arquiteturais, incluindo LangGraph Coding Coordinator, memória 4-stores e ownership Codex/Claude.
- `docs/architecture`: relatórios e desenhos técnicos, incluindo `local-first-platform.md` e `coding-agent-runtimes.md`.
- `docs/engineering/chavess.md` e `docs/implementation/LOCAL-PLATFORM-MIGRATION.md`: fronteiras, proveniência e limitações da integração.
- `.napse/decisions/0003-f4-skills-workflow-boundaries.md`: ownership .napse/.chavess, SDK Skills, memória, policies e workflow F4.
- `.napse/missions/F4-agent-workflow-skills-engine.md` + `F4.1`–`F4.5`: macro-sprint e cinco missões executáveis da Agent Workflow & Skills Engine.
- `docs/runbooks`: runbooks operacionais.

## Tests

- `tests/unit`: testes de contratos, API, CLI, memória e skills (incluindo `test_memory_skill.py`, `test_search_skill.py`, `test_policy_skill.py`, `test_audit_skill.py`, `test_tooling_skill.py`, `test_retrieval_config.py` e `test_retrieval_bindings.py`, `test_workflow_compiler.py`), Graphify, runtime e worker.
- `tests/contract`: gates de contrato REST/MCP/core.
- `tests/integration`, `tests/e2e`, `tests/evals`: scaffolds para próximos gates.
