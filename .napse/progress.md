# NAF SDK — Progress Snapshot

Atualizado em 2026-06-07 por Codex.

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

## Fontes Vivas Atualizadas Nesta Sessão

- Notion `NAF SDK — Especificação Técnica`: missão Claude de memória e avaliação
  de ordem adicionadas.
- Notion `Napse Core`: skill check de memória/contexto adicionado.
- Notion página criada:
  `Missão Claude — NAF Memory production wiring`
  (`https://app.notion.com/p/37968944b1d181e494bad72ef3e51f04`).
- Linear NAPSE-26: comentário `7fffed02-7955-47d9-b82f-5556bbd8ccee`.
- Linear NAPSE-30: comentário `5be53dcb-9b22-43ab-8a5e-a4ad54c16992`.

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
  owner: "Claude Code"
  branch: "claude/frontend-coding-agent-console"
  worktree: "C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web"
  mission: "F2-memory-production-wiring"
  handoff: ".napse/missions/handoffs/F2-claude-memory-system.md"
  context_summary: ".napse/context/context-summary-claude-memory-system.md"
  scope: "Implementar NAF Memory conforme Notion: wiring real Postgres/Qdrant, adapters Redis/Neo4j, validação de memória ativa, context packs/episódios/validation reports e superfícies REST/MCP/CLI quando couberem."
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
  blockers:
    - "Não criar branches paralelas extras."
    - "Cada agente atualiza a própria task no Notion e no Linear."
    - "Não tratar MemoryCortex/AgentCortex como módulos deste repo."
```
