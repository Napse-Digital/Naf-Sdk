# F2 Claude Mission — NAF Memory Production Wiring

Owner: Claude Code  
Branch: `claude/frontend-coding-agent-console`  
Worktree: `C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web`  
Repo canonico: `C:/Users/Usuário/Desktop/naf sdk`  
Data local: 2026-06-07

## Missao

Implementar o sistema de memoria conforme o Notion manda para o NAF SDK, sem
misturar nomes ou responsabilidades do CortexOS.

O alvo e `NAF Memory` dentro do NAF Kernel. `MemoryCortex`, `AgentCortex` e
outros `Cortex*` ficam reservados para o CortexOS, projeto paralelo construido
sobre este kernel.

## Fontes obrigatorias antes de codigo

1. `docs/prompts/NAF_SDK_MASTER_PROMPT.md`
2. `.napse/context/product.md`
3. `.napse/context/architecture.md`
4. `.napse/progress.md`
5. `.napse/context/context-summary-claude-memory-system.md`
6. Notion:
   - `NAF SDK — Especificação Técnica`
   - `Napse Core`
7. Linear:
   - NAPSE-14
   - NAPSE-15
   - NAPSE-26
   - NAPSE-27
   - NAPSE-30

## Contratos e servicos que devem guiar a implementacao

### Contrato canonico de memoria

- `packages/core/src/naf_sdk/contracts/models.py`
  - `MemoryItem`
  - `MemoryItemKind`
  - `MemoryStatus`
  - `MemoryScope`
  - `AgentScope`
  - `TrustLevel`

Nao criar shape paralelo no frontend, API, MCP ou worker. Se faltar campo,
evoluir o contrato canonico primeiro e ajustar testes.

### Postgres source of truth

- `packages/core/src/naf_sdk/memory/store.py`
  - `MemoryStore`
  - `MemorySearchFilters`
  - `MemorySearchOptions`
  - `PostgresMemoryStore`
  - `validate_active_memory_cache`
- `infra/migrations/versions/0002_memory_items.py`

Entregar wiring por configuracao/env para Postgres real, mantendo fallback
deterministico local para testes. Postgres continua sendo a fonte transacional
de `MemoryItem`, episodios, eventos/auditoria e metadados de sessao.

### Redis short-lived state

- `packages/core/src/naf_sdk/memory/services.py`
  - `SessionCache`
  - `InMemorySessionCache`

Implementar adapter Redis concreto para sessao curta, contexto reduzido, locks,
rate limit e fila leve quando configurado. O fallback local deve continuar
existindo para testes e bootstrap sem servico externo.

### Qdrant semantic retrieval

- `packages/connectors/src/naf_connectors/qdrant/memory_store.py`
  - `QdrantMemoryStore`
  - `QdrantHttpTransport`

Qdrant ja existe como adapter HTTP. A proxima entrega deve ligar por env/config,
garantir schema/collection, tratar indisponibilidade sem quebrar o worker e
manter Postgres como source of truth.

### Neo4j / graph memory

- `packages/core/src/naf_sdk/memory/services.py`
  - `GraphMemoryAdapter`
  - `InMemoryGraphMemoryAdapter`
- `packages/core/src/naf_sdk/graphify/repository.py`

Implementar adapter Neo4j concreto para relacoes, GraphRAG e contexto
conectado. Ate Neo4j estar disponivel, o fallback local/Graphify segue como
compatibilidade funcional, nao como produto final.

### Context pack e higiene de memoria ativa

- `packages/core/src/naf_sdk/memory/context_pack.py`
- `.napse/policies/retrieval.yaml`
- `.napse/policies/freshness.yaml`
- `.napse/policies/trust-levels.yaml`

O agente precisa validar a propria memoria antes do retrieval. Missoes e tasks
finalizadas nao podem aparecer na memoria ativa; devem ser removidas/arquivadas
do cache recuperavel e preservadas apenas como historico sumarizado.

### API, MCP e CLI

Regra: `apps/mcp` deriva contratos de `apps/api`. Nao inventar superficie
MCP paralela.

Endpoints/read models esperados para esta entrega, se couberem no slice:

- `GET /v1/memory/search`
- read model de itens de memoria para o frontend trocar mock por client real
- read model de context packs
- read model de episodios de memoria
- read model de validation reports
- descritores MCP derivados dos mesmos `operation_id`
- CLI correspondente apenas como casca operacional sobre o core

Se o escopo ficar grande, priorizar ordem:

1. Wiring real Postgres + Qdrant por config/env.
2. Adapter Redis concreto.
3. Adapter Neo4j concreto.
4. REST/MCP/CLI para leitura operacional.
5. Frontend read-only do Coding Coordinator.

## Relatorio Notion obrigatorio ao finalizar

Ao terminar a missao, Claude deve escrever no Notion um relatorio detalhado:

Titulo sugerido: `Boas praticas para agentes de IA em producao — NAF SDK stack`

Conteudo minimo:

- LangGraph: grafos deterministas, checkpoints, idempotencia, HITL e retries.
- FastAPI: contratos versionados, operation IDs estaveis, readiness/health.
- Postgres + RLS: source of truth, isolamento tenant, migrations, auditoria.
- Redis: TTL, locks distribuidos, rate limit e cache de contexto.
- Qdrant: collections, embeddings, filtros por tenant/status/trust e fallback.
- Neo4j: relacoes explicitadas, GraphRAG, limites de travessia e explainability.
- MCP: tools externas como conectores, descoberta, schemas, credenciais seguras.
- OpenRouter: roteamento de modelos, fallback, custo e controle de providers.
- Langfuse: traces, prompts, custo, latencia, failures e replay.
- Seguranca: prompt injection, tool permissions, secrets, PII/PHI, isolamento.
- Evals: manifesto, casos, baseline, PASS antes de ativacao ou release.
- Operacao: observabilidade, incidentes, rollback, rate limits e runbooks.
- Memoria: separar memoria ativa de historico finalizado; resumir progresso ao fim de cada sessao.

Claude deve atualizar a propria task no Notion e no Linear quando as tools
estiverem callable. Codex nao centraliza mais o state-sync externo do Claude.

## Avaliacao de coerencia Linear antes de implementar

O Linear esta parcialmente fora de ordem:

- NAPSE-14 e NAPSE-15 ainda estao em `CortexOS — Kernel minimo`, mas parte do
  trabalho tecnico foi reorientada para o NAF Kernel.
- NAPSE-26 e NAPSE-27 estao em Backlog, embora memoria/runtime/API/MCP ja
  tenham slices parciais em `main`.
- NAPSE-30 esta em Backlog, mas o esqueleto e a primeira slice do Coordinator
  ja foram entregues.

Conclusao operacional: implementar agora e coerente apenas se a entrega for
tratada como `NAF Memory production wiring` no SDK, nao como fechamento completo
de `MemoryCortex`/`AgentCortex` no CortexOS. Antes de codar, Claude deve comentar
na propria issue escolhida qual recorte assume e quais predecessoras continuam
parciais.

## Gates obrigatorios

Sempre:

- `git worktree list`
- `git status --short --branch`
- `uv sync --all-packages`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run python -m pyright`
- `uv run python -m pytest -q`
- `uv run naf policy check --root .`

Se tocar worker/grafo/memoria:

- `uv run naf mission run .napse/missions/mission-001-coding-agent.yaml --root .`

Se tocar frontend:

- `pnpm -C apps/web lint`
- `pnpm -C apps/web build`
- `rg -n "NAF SDK" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md`

Se Docker estiver disponivel e credenciais/env locais existirem:

- smoke Postgres/Redis/Qdrant/Neo4j via compose, sem commitar secrets.

## Skills relevantes

No Notion, Napse Core preve `/context-pack`, `/session-summarize`,
`/memory-write`, `/memory-retrieve` e `/checkpoint`.

No codigo atual, `packages/napse-core` ainda nao implementa essas skills. Elas
existem como catalogo/linguagem. A implementacao executavel equivalente vive em:

- `packages/core/src/naf_sdk/memory/context_pack.py`
- `packages/core/src/naf_sdk/memory/store.py`
- `packages/core/src/naf_sdk/memory/services.py`
- `packages/core/src/naf_sdk/runtime/coding_agent/graph.py`
- `.napse/context/*`
- `.napse/memory/*`

Nao bloquear a missao procurando comandos que ainda nao existem no
`packages/napse-core`.

## Bloqueios conhecidos

- Branch remota `codex/backend-cli-mcp-ci-memory` ainda e default branch no
  GitHub e so pode ser deletada apos mudar default para `main`.
- Nao criar branches paralelas extras. A unica branch de trabalho esperada
  agora e `claude/frontend-coding-agent-console`.
- `.env.example` e similares nao devem ser enviados: regra `*.env.example`
  esta no `.gitignore`.
