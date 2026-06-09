# NAF SDK — Progress Snapshot

Atualizado em 2026-06-09 por Claude Code.

Este arquivo deixou de ser diário acumulado. O histórico detalhado continua em
Git, Notion e Linear; aqui fica apenas o estado operacional atual, pendências
ativas e próximo agente. Isso evita que missões finalizadas voltem como memória
ativa.

## Estado Atual

- Repo canônico: `C:/Users/Usuário/Desktop/naf sdk`.
- Branch canônica: `main`.
- `main` está pushada em `origin/main`.
- Worktree ativo do Claude: `C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web`.
- Branch ativa do Claude: `claude/frontend-coding-agent-console`.
- Worktrees Codex antigos foram removidos.
- A pasta `C:/Users/Usuário/Desktop/napse/napse agents` é área operacional
  reutilizável, não fonte canônica.
- `CORTEXos` é projeto paralelo sob o kernel, fora deste repositório.

## Regras Operacionais Vigentes

- Plan mode antes de código.
- Um único escritor por task, com lock em `.napse/locks/`.
- Codex e Claude usam worktrees separados quando trabalham em paralelo.
- Cada agente atualiza a própria task no Notion e no Linear quando as tools
  estiverem callable.
- Codex cria a próxima missão do Claude; Claude devolve a próxima missão do
  Codex no handoff.
- Notion e Linear são MCPs/tools externos conectados, não dependências internas
  do kernel.
- Missões e tasks finalizadas não entram em memória ativa/retrieval.
- Cache gerado em `.napse/context/*` e `.napse/memory/*` deve ser regenerável,
  não checkpoint canônico.

## Entregas Já Fechadas

- Bootstrap do monorepo Python 3.12 + uv.
- FastAPI, LangGraph mínimo, Docker Compose e observabilidade local.
- Contratos base, dynamic workflows e control plane read models F0.
- Frontend control plane em `apps/web`, com épico de páginas concluído por
  Claude.
- F2 Coding Coordinator / AI-first layer por Codex:
  - LangGraph local-first em `packages/core`.
  - Worker wrapper em `apps/worker`.
  - Graphify local.
  - NAF Memory base com Postgres source of truth, Qdrant adapter HTTP,
    cache Redis-shaped local e fallback graph local.
  - Context pack governado.
  - Validação da memória ativa.
  - CLI `naf understand/graphify/memory/mission/eval/policy`.
- Regra `*.env.example` adicionada ao `.gitignore`; exemplos de env não devem
  ser enviados.
- F2 NAF Memory production wiring (prioridades 1–4) por Claude (commit `4124be8`):
  - `MemorySettings.from_env()` + `build_memory_store()` (core) e
    `build_memory_components()` (connectors), Postgres source-of-truth com
    fallback determinístico in-memory.
  - Adapters concretos `RedisSessionCache` (TTL + lock) e
    `Neo4jGraphMemoryAdapter` (MERGE + travessia), com clientes injetáveis.
  - Runtime graph com `vector_store` (merge semântico) + persistência de
    validation reports; worker e CLI compõem memória a partir de `NAF_*`.
  - REST/MCP/CLI de leitura: `/v1/memory/{search,context-packs,episodes,validation-reports}`
    com descriptors MCP 1:1 e cascas CLI.
  - Adapters existem mas ainda não consumidos em profundidade no worker;
    retrieval vetorial degenerado sem embeddings reais.

## Fontes Vivas Atualizadas Nesta Sessão

- Linear reconciliado para refletir `main` (`c5437bd`): NAPSE-26/27/29/32/35
  movidas Backlog→In Progress com comentário de reconciliação.
- NAPSE-9 (bootstrap NAF SDK mal-alocada no projeto CortexOS Kernel): comentário
  de recomendação postado (mover para `NAF SDK — MVP` + Done); a mudança de
  projeto/status aguarda confirmação do dono.
- Nova regra de state-sync sem drift gravada em `CLAUDE.md` (Regra zero) e
  `.napse/context/sources.yaml` (`operational_rules.state_sync.no_drift_rule`):
  ao fim de cada tarefa, mover o status da issue e atualizar Notion; issue com
  slice em `main` não fica em Backlog.
- (Sessão anterior) Notion `Missão Claude — NAF Memory production wiring` +
  relatório `Boas práticas para agentes de IA em produção — NAF SDK stack`.

## Avaliação De Ordem

- A próxima entrega é coerente como `NAF Memory production wiring` no NAF SDK.
- Não é coerente tratar esta entrega como fechamento de `MemoryCortex` ou
  `AgentCortex`; esses nomes pertencem ao CortexOS.
- NAPSE-14/15 continuam no projeto `CortexOS — Kernel mínimo`.
- NAPSE-26/27/30 continuam em Backlog apesar de slices parciais já estarem em
  `main`; o próximo agente deve declarar o recorte antes de codar.

## Skill Check Napse Core

- Notion prevê `/context-pack`, `/session-summarize`, `/memory-write`,
  `/memory-retrieve` e `/checkpoint`.
- `packages/napse-core` ainda não implementa essas skills; contém README e
  `roles.py`.
- A implementação executável equivalente vive hoje em:
  - `packages/core/src/naf_sdk/memory/context_pack.py`
  - `packages/core/src/naf_sdk/memory/store.py`
  - `packages/core/src/naf_sdk/memory/services.py`
  - `packages/core/src/naf_sdk/runtime/coding_agent/graph.py`

## Cache Limpo

Removidos por serem gerados, deriváveis e não servirem continuidade canônica:

- `.napse/context/repo-graph.json`
- `.napse/context/repo-understanding.json`
- `.napse/context/context-packs/mission-001-coding-agent.json`
- `.napse/memory/episodes/mission-001-coding-agent.json`
- caches Python/pytest/ruff fora de `.napse/`.

Esses artefatos agora ficam ignorados no `.gitignore` e devem ser regenerados
por CLI/grafo quando necessários.

## Próximo Agente

```yaml
next_agent:
  owner: "Codex"
  branch: "codex/f3-memory-deepening"
  worktree: "worktree próprio do Codex, separado do worktree do Claude"
  mission: "F3-memory-deepening"
  handoff: ".napse/missions/handoffs/F3-codex-memory-deepening.md"
  scope: "Aprofundar NAF Memory: embeddings reais para Qdrant, consumo de Redis (lock/session) e Neo4j (relações) no worker, RLS/isolamento tenant no Postgres, SearchSkill híbrido e smoke ao vivo via compose."
  required_gates:
    - "git worktree list"
    - "git status --short --branch"
    - "uv sync --all-packages"
    - "uv run ruff check ."
    - "uv run ruff format --check ."
    - "uv run python -m pyright"
    - "uv run python -m pytest -q"
    - "uv run naf policy check --root ."
    - "uv run naf mission run .napse/missions/mission-001-coding-agent.yaml --root . se tocar worker/grafo/memoria"
    - "smoke integration via compose se Docker disponível, sem secrets"
  blockers:
    - "Worktree separado do Claude; não criar branches paralelas extras além de codex/f3-memory-deepening."
    - "Não tocar apps/web — frontend é lane do Claude."
    - "apps/mcp deriva de apps/api (paridade no teste de contrato)."
    - "Cada agente atualiza a própria task no Notion e no Linear (NAPSE-26/27)."
    - "Não tratar MemoryCortex/AgentCortex como módulos deste repo."
  proxima_missao_do_par_claude: "Prioridade 5 — frontend read-only do Coding Coordinator em apps/web, trocando mocks por clients reais de /v1/memory/*. Codex deve formalizar essa missão no handoff de fechamento."
```
