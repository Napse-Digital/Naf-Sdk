# NAF SDK — Repository Map

Atualizado em 2026-06-07. Este mapa e um índice operacional resumido, não uma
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
- `.napse/missions/*.md`: missões históricas/contratos de execução.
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

## Packages

- `packages/core`: contratos, runtime LangGraph, control plane read models, memória, Graphify e Coding Coordinator.
- `packages/cli`: CLI operacional `naf`.
- `packages/connectors`: registry e adapters concretos, incluindo Qdrant.
- `packages/napse-core`: esqueleto build-time do Napse Core; atualmente README + roles. Skills de memória/contexto ainda não estão implementadas aqui.
- `packages/shared`: pacote compartilhado mínimo.

## Infra

- `infra/compose`: Docker Compose local para Postgres, Redis, Qdrant, Neo4j, Langfuse e dependências.
- `infra/docker`: Dockerfiles da API/worker.
- `infra/migrations`: Alembic, incluindo `0002_memory_items.py`.
- `infra/ci`: documentação de CI.

## Docs

- `docs/adr`: decisões arquiteturais, incluindo LangGraph Coding Coordinator, memória 4-stores e ownership Codex/Claude.
- `docs/architecture`: relatórios e desenhos técnicos.
- `docs/runbooks`: runbooks operacionais.

## Tests

- `tests/unit`: testes de contratos, API, CLI, memória, Graphify, runtime e worker.
- `tests/contract`: gates de contrato REST/MCP/core.
- `tests/integration`, `tests/e2e`, `tests/evals`: scaffolds para próximos gates.
