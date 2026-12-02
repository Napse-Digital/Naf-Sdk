# NAF SDK — Progress Snapshot

Atualizado em 2026-12-02.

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

- Consolidação da plataforma local (PR #2):
  - Desktop importado em `apps/desktop` a partir do snapshot `589358e`; control plane Electron local.
  - Chavess vendorizado em `tooling/chavess` no commit `955bd03`; harness opcional de engenharia, sem dependência universal e sem ownership de identidade/runtime NAF.
  - Adapters locais Codex CLI e Claude Code integrados ao Coding Coordinator; execução opt-in, read-only/plan por padrão, escrita e egress com approvals explícitos.
  - Fronteira local-first documentada: sem execução hospedada e sem fallback silencioso local→cloud.
  - Limitações remanescentes registradas em `docs/implementation/LOCAL-PLATFORM-MIGRATION.md`: streaming/cancelamento, Approval Center persistente, isolamento OS/rede, exposição de runtimes via API/worker/IPC e módulos Desktop ainda incompletos.
- Compose de observabilidade: MinIO/SILO serve armazenamento S3 para eventos/mídia do Langfuse (não memória NAF); `minio-init` prepara o bucket e Langfuse aguarda `service_completed_successfully`.
- Evidência pré-merge: CI run `46992754179`, commit `87eaea4`: Ruff format/lint, Pyright, unit, contrato REST↔MCP, bring-up dos serviços persistentes e API `/health` passaram. Os gates do HEAD de integração final ainda serão executados após reconciliar com a main.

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
- F3 NAF Memory deepening (commits `625b614`, `906d169`), smoke ao vivo dos 4 stores:
  - Embeddings reais (`DeterministicEmbeddingProvider` default + `HttpEmbeddingProvider`)
    + `QdrantMemoryStore.ensure_collection`; fim do vetor `[0.0]`.
  - Hybrid search (relacional + vetorial + grafo) em `memory/search.py`, wirado no grafo.
  - Worker/CLI consomem Redis (lock single-writer) e Neo4j (relações episode→mission +
    módulos); episódios embedados no Qdrant.
  - RLS por tenant: migration `0003_memory_rls` + `PostgresMemoryStore` `tenant_id`/`role`
    (RLS bypassa superuser → app roda sob role restrito).
  - `tests/integration` dos 4 stores (fixture `services_up` skip-if-down).
  - Fix: `alembic.ini` → `postgresql+psycopg` (migrations rodam no psycopg3 do projeto).

## Fontes Vivas Atualizadas Nesta Sessão

- F3 entregue e validado ao vivo (docker compose 4 stores). Linear NAPSE-26
  (comentário `271c8a9e`) e NAPSE-32 (comentário `c0da7bfd`) atualizados; ambas
  seguem In Progress.
- NAPSE-9 continua aguardando decisão do dono (mover projeto + Done) — bloqueado
  por guardrail; comentário de recomendação já postado.
- Regra de state-sync sem drift vigente (`CLAUDE.md` + `sources.yaml`).

## Avaliação De Ordem

- A próxima entrega é coerente como `NAF Memory production wiring` no NAF SDK.
- Não é coerente tratar esta entrega como fechamento de `MemoryCortex` ou
  `AgentCortex`; esses nomes pertencem ao CortexOS.
- NAPSE-14/15 continuam no projeto `CortexOS — Kernel mínimo`.
- NAPSE-26/27/29/32/35 estão In Progress refletindo os slices em `main`; NAPSE-30
  segue Backlog (sem slice). NAPSE-9 aguarda decisão do dono (mover projeto + Done).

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
  mission: "F4-skills-and-workflow-runner"
  scope: "Materializar as 6 SDK skills (Context/Memory/Search/Tooling/Audit/Policy) como unidades em packages/core/.../skills/ reusando memory/search.py (hybrid), context_pack, policies e adapters; engine Workflow/Step com runner mínimo sobre LangGraph + endpoints /v1/workflows e /v1/workflows/{id}/run (NAPSE-26). ToolingSkill outbound MCP = NAPSE-31."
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
    - "smoke integration via compose quando tocar stores"
  blockers:
    - "apps/mcp deriva de apps/api (paridade no teste de contrato)."
    - "Estado sincronizado sem drift: mover status no Linear + atualizar Notion ao fim da tarefa."
    - "Não tratar MemoryCortex/AgentCortex como módulos deste repo."
    - "NAPSE-9 aguarda decisão do dono (mover projeto + Done)."
  notas_operacionais:
    - "Há Postgres local na 5432: para smoke ao vivo, republicar o container em 5433 (POSTGRES_PORT=5433 docker compose up) e apontar NAF_DATABASE_URL/alembic para 5433."
    - "RLS bypassa superuser: validar isolamento sob role não-superusuário (ver tests/integration)."
  pendencias_abertas:
    - "Prioridade 5 — frontend read-only do Coding Coordinator em apps/web, trocando mocks por clients reais de /v1/memory/* (lane frontend)."
    - "Habilitar jobs rls-tenant-isolation/e2e/evals/deploy no CI (NAPSE-32)."
```

## 2026-12-02 — Ajuste de formatação após reconciliação

- [x] CI do merge commit apontou uma única linha a reformatar em `tests/integration/test_memory_stores.py` (gate Ruff format; nenhum outro gate foi executado depois desse bloqueio).
- [x] Correção limitada à quebra de linha do call de busca Qdrant; sem alteração de comportamento.
- [x] Reexecutar todos os gates no novo HEAD integrado.

## 2026-12-02 — Correção Ruff aplicada

- [x] Capturado o diff exato: duas chamadas estavam quebradas desnecessariamente; Ruff as mantém em uma única linha.
- [x] Aplicado o diff oficial em `tests/integration/test_memory_stores.py`.
- [x] Removida a instrumentação temporária do workflow; restaurado `ruff format --check .`.
- [x] Reexecutar todos os gates no HEAD corrigido.

## 2026-12-02 — Healthcheck HTTP explícito da NAF API

- [x] Observado: todos os serviços persistentes chegaram a estado saudável e `minio-init` terminou com sucesso; em um evento push isolado, o host smoke recebeu reset TCP (curl 56), enquanto o PR-event smoke passou.
- [x] Identificada a lacuna: `naf-api` não tinha healthcheck Compose que verificasse o endpoint HTTP; `--wait` podia aguardar apenas o container em execução.
- [x] Adicionado healthcheck interno real em `http://127.0.0.1:8000/health` e retries limitados no smoke externo.
- [x] Reexecutar gates finais no novo HEAD antes do merge.


## 2026-12-02 — PR #2 integrada em main

- [x] PR #2 `Consolidate Napse Digital as a local platform and adopt Chavess` saiu de draft e foi mesclada em `main`.
- Merge commit: `6f32b0f9c9df77bdb1a018762991a86993e6691c` (HEAD de main após o merge).
- HEAD validado antes do merge: `943b6de615bd28ff8bde7c2ad54fd893414806c0`.
- [x] NAF CI push e pull request passaram: Ruff format/lint, Pyright, unit, REST↔MCP, Compose e API health smoke.
- [x] Compose confirmou os nove serviços persistentes saudáveis; `minio-init` terminou com sucesso antes de Langfuse Web/Worker; healthcheck HTTP interno e smoke externo de `/health` passaram.
- [x] Chavess Harness CI passou typecheck, testes, build e inicialização/auditoria do fixture descartável.
- [x] Napse Desktop CI passou TypeScript, testes unitários e build Electron.
- [x] Os workflows pós-merge em `main` também passaram: NAF CI, Chavess Harness CI e Napse Desktop CI.
- O checkpoint completo e os SHAs/runs de evidência estão em `.napse/context/sources.yaml`.
