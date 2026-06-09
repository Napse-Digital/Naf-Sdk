# F3 Codex Mission — NAF Memory deepening + live validation

> ✅ **Entregue em 2026-06-09** (commits `625b614`, `906d169`), smoke ao vivo dos 4
> stores validado. Próxima missão: `F4-skills-and-workflow-runner` (ver
> `.napse/progress.md` → next_agent). Pendência separada: frontend prioridade 5.

Owner: Codex
Branch: `codex/f3-memory-deepening` (worktree próprio, separado do worktree do Claude)
Repo canônico: `C:/Users/Usuário/Desktop/naf sdk`
Gerado por: Claude Code em 2026-06-08 (após `F2-memory-production-wiring`, commit `4124be8`)

## Contexto entregue pelo Claude (o que o par te deixou)

O wiring de produção da NAF Memory (prioridades 1–4) já está em `main`:

- `naf_sdk/memory/factory.py`: `MemorySettings.from_env()` + `build_memory_store()` (Postgres source-of-truth com probe e fallback in-memory) + `seed_memory_items()`.
- `naf_connectors/memory.py`: `build_memory_components()` (Postgres + Qdrant + Redis + Neo4j com fallback).
- `naf_connectors/redis/session_cache.py`: `RedisSessionCache` (TTL + lock distribuído), cliente injetável.
- `naf_connectors/neo4j/graph_memory.py`: `Neo4jGraphMemoryAdapter` (MERGE + travessia limitada), driver injetável.
- Runtime graph aceita `vector_store` (merge semântico + Postgres autoritativo) e persiste `MemoryValidationReport` em `.napse/memory/validation/`.
- REST/MCP/CLI de leitura: `/v1/memory/{search,context-packs,episodes,validation-reports}`.

Adapters concretos existem mas **ainda não são consumidos em profundidade** pelo worker, e o retrieval vetorial é degenerado (sem embeddings reais).

## Missão

Aprofundar a NAF Memory no kernel e validar contra serviços reais (F3/F4, NAPSE-26 hybrid retrieval).

Escopo proposto:

1. **Embeddings**: provider de embeddings (OpenRouter ou local) alimentando `QdrantMemoryStore.upsert` e o vetor real em `retrieve_memory`. Sem embedding → manter fallback atual.
2. **Worker consome Redis/Neo4j**: lock single-writer via `RedisSessionCache` em torno do mission run; relações (episode→mission, edges do Graphify) via `Neo4jGraphMemoryAdapter`.
3. **Postgres RLS / isolamento por tenant**: políticas por `tenant_id` + migration; testes de isolamento.
4. **SearchSkill híbrido** (relacional + vetorial + grafo) rumo ao F4/NAPSE-26.
5. **Smoke ao vivo** via `infra/compose` para Postgres/Redis/Qdrant/Neo4j: testes marcados `integration`, sem commitar secrets.

## Gates obrigatórios

- `git worktree list` · `git status --short --branch`
- `uv sync --all-packages`
- `uv run ruff check .` · `uv run ruff format --check .`
- `uv run python -m pyright`
- `uv run python -m pytest -q`
- `uv run naf policy check --root .`
- Toca worker/grafo/memória → `uv run naf mission run .napse/missions/mission-001-coding-agent.yaml --root .`
- Se Docker disponível → smoke `integration` via compose, sem secrets.

## Bloqueios e regras

- Worktree separado do Claude; **não criar branches paralelas extras** além de `codex/f3-memory-deepening`.
- **Não tocar `apps/web`** — frontend é lane do Claude.
- `apps/mcp` deriva de `apps/api` (paridade no teste de contrato).
- `MemoryCortex`/`AgentCortex` não são módulos deste repo.
- Cada agente atualiza a própria task no Notion e no Linear (NAPSE-26/27).

## Próxima missão do par (Claude) — devolva no seu handoff

Prioridade 5 do recorte original: **frontend read-only do Coding Coordinator** em `apps/web`, trocando os mocks pelos clients reais de `/v1/memory/*`. Gere essa missão para o Claude ao fechar, com escopo, áreas (`apps/web/**`), gates de frontend (`pnpm -C apps/web lint/build`, `rg -n "NAF SDK" apps/web`) e bloqueios.
