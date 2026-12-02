# NAF SDK — Progress

Running journal de execução. Atualizado por agentes ao final de cada task e de
cada sessão, sem exceção.

## 2026-06-04 — Missão 0 (bootstrap)

- [x] Leitura das fontes de verdade: Notion (NAF SDK PRD, Especificação Técnica, Arquitetura Técnica, Arquitetura da Empresa, NOF, Napse Core) + Linear (NAPSE-5, 6, 7, 8, 20).
- [x] Síntese registrada em `.napse/context/product.md` e `.napse/context/architecture.md`.
- [x] Diretório `NAPSE SKD` (vazio, herdado) removido.
- [x] Git inicializado em branch `main`.
- [x] Python 3.12.13 instalado via uv. uv 0.11.19 instalado em `~/.local/bin`.
- [x] `.gitignore` e `.python-version` criados.
- [x] Contrato `.napse/` completo (config, contexto, missões, tasks, memória, decisões, evals, init scripts).
- [x] `AGENTS.md`, `CLAUDE.md`, `docs/prompts/NAF_SDK_MASTER_PROMPT.md` escritos.
- [x] Skeleton do monorepo criado (`packages/`, `apps/`, `agents/`, `tests/`, `infra/`, `docs/`).
- [x] uv workspace + lockfile (`uv.lock`).
- [x] GitHub Actions CI básico (`.github/workflows/ci.yml`) — lint, typecheck, unit, coverage.
- [x] Gates locais: ruff format ✓, ruff check ✓, pyright ✓ (0 errors).
- [x] MCPs Notion + Linear documentados em `.mcp.json` (Claude Code).
- [x] MCPs Notion + Linear adicionados ao Codex (`~/.codex/config.toml`).
- [x] Reconciliação Linear executada (ver bloco abaixo).
- [x] Commit checkpoint `83dd1b3` (51 arquivos, 1983 inserções).
- [ ] **Push pendente** — aguarda autorização explícita + criação do repo remoto.

## 2026-06-04 — Reconciliação Linear

### Projeto criado
- **`NAF SDK — MVP`** (id `e09cbd82-6a6f-488c-8232-77edc7c68467`, prioridade Urgent).
  - URL: https://linear.app/gabrielchaves/project/naf-sdk-mvp-364cd59c3282

### Issues novas (todas no projeto `NAF SDK — MVP`)
| ID | Título | Prioridade |
|---|---|---|
| NAPSE-26 | F4 — Skills & Workflows | High |
| NAPSE-27 | F7 — Endpoints REST e contratos MCP versionados | High |
| NAPSE-28 | F8 — Dogfooding interno (Agente de Gestão do Conhecimento) | Medium |
| NAPSE-29 | naf-mcp — servidor MCP da Napse (superfícies plataforma + interna) | High |
| NAPSE-30 | napse-core — Harness, missões, tasks, gates, state-sync e skills build-time | High |
| NAPSE-31 | ToolingSkill — outbound MCP client | High |
| NAPSE-32 | CI/CD GitHub Actions completo | High |
| NAPSE-33 | Adapter Notion headless (credencial de serviço) | Medium |
| NAPSE-34 | Frontend NAF SDK — épico separado | Low |

### Comentários de ajuste (não destrutivos)
- **NAPSE-9** — cross-link com Missão 0 + lista do que falta para fechar F0.
- **NAPSE-13** — escopo reduzido a MCP-only no MVP; Evolution/WhatsApp adiados.
- **NAPSE-16** — escopo reduzido a GovernanceCortex base; Cortex-específicos saem para outras issues.
- **NAPSE-18** — realinhada para épico frontend separado (NAPSE-34).
- **NAPSE-19** — demo de vertical, materializada após Gate de CortexOS.

### Pendente (não destrutivo, para próxima sessão)
- Mover NAPSE-9, 10, 11, 13, 14, 15, 16 de `CortexOS — Kernel mínimo` → `NAF SDK — MVP` (decisão do humano).
- Revisar ocorrências históricas de `ClinicCortex` na página "Arquitetura da Empresa"; bloco de decisão arquitetural atualizado em 2026-06-04.
- Preencher página Notion `NOF (Napse Operation Framework)` antes de F8 iniciar.

## 2026-06-04 — M0.12 `/state-sync`: tools, CLI, frontend e cache checkpoint

### Linear

- [x] Comentário de fronteira adicionado em **NAPSE-13**: WhatsApp/Evolution são adapters posteriores configuráveis, não parte do núcleo atual.
- [x] Comentário de contrato adicionado em **NAPSE-29**: `naf-mcp` expõe primitivas genéricas de Tool/Connector.
- [x] Comentário de fronteira adicionado em **NAPSE-31**: ToolingSkill é mecanismo outbound genérico, sem conhecimento de canais concretos.
- [x] Comentário de direção adicionado em **NAPSE-34**: frontend será control plane futuro e aguarda imagens de referência.
- [x] **NAPSE-35** criada: `NAF CLI — control plane via terminal + identidade NAPSE em @`.
- [x] NAPSE-35 vinculada por comentário a NAPSE-13, 27, 29, 31 e 34.

### Notion

- [x] `NAF SDK — PRD`: decisão de escopo sobre tools e superfícies adicionada.
- [x] `NAF SDK — Especificação Técnica`: fronteira técnica Tool/Connector e control planes adicionada.
- [x] `Arquitetura da Empresa`: posição arquitetural do NAF SDK, adapters, CLI e frontend adicionada.
- [x] Verificação: exatamente um bloco novo em cada página, sem duplicatas.

### Regra do framework

- [x] **Cache checkpoint obrigatório ao final de toda sessão** registrado no contrato operacional.
- [x] Mínimo obrigatório: atualizar `.napse/progress.md` e `.napse/context/sources.yaml`.
- [x] Atualizar `.napse/memory/LEARNINGS.md` e contextos quando houver decisão, aprendizado ou mudança de síntese.
- [x] CLI e frontend deverão tornar progresso, estado e pendências mais visíveis ao usuário, sem substituir o cache operacional.

### Estado local verificado

- Ruff format/check: passam.
- Pyright: passa.
- Pytest/coverage: falha porque ainda não existem testes e a cobertura é 0%.
- YAML operacional: parse validado para config, sources e manifesto de agente.
- Chavess upstream: typecheck passa; 7 arquivos/16 testes passam.
- Git remoto: ainda não configurado.
- Commit de fechamento: pendente após sincronização e correção do gate unit/coverage.

## 2026-06-04 — M0.13 upstream Chavess + eval obrigatório por agente

### Harness Napse Core sobre upstream Chavess

- [x] Engine/control plane upstream identificado em `Desktop/herness/chavess`.
- [x] Chavess validado: `pnpm typecheck` passa.
- [x] Chavess validado: `pnpm test` passa (7 arquivos, 16 testes).
- [x] Lacuna confirmada: adapter Napse Core ainda não materializado para
  Python/uv/`pyproject.toml`/`.napse/`.
- [x] Decisão: Chavess é upstream técnico; Napse Core encapsula via adapter.
- [x] `.napse/` confirmado como única nomenclatura e contrato exposto.
- [x] NAPSE-30 espelhada localmente com critérios do adapter.
- [x] Relatório técnico criado em `docs/architecture/harness-chavess-audit.md`.

### Evals por agente

- [x] Eval por agente promovido a invariante do framework.
- [x] Ativação/release bloqueados sem manifesto, casos, baseline e PASS.
- [x] Contrato mínimo documentado em `.napse/evals/agents/README.md`.
- [x] Manifesto inicial de `knowledge-management` criado como `blocked`.
- [x] Gate `eval_contract_per_agent` adicionado ao contrato operacional.

### CLI e relatório

- [x] Telas e comandos planejados documentados em
  `docs/architecture/naf-cli-control-plane.md`.
- [x] Mapa funcional das telas do frontend documentado em
  `docs/architecture/naf-frontend-control-plane.md`.
- [x] Relatório consolidado criado em
  `docs/architecture/control-planes-report.md`.
- [x] Identidade visual do frontend mantida pendente das imagens de referência.
- [x] Relatório final publicado no Notion.
  - URL: https://app.notion.com/p/37568944b1d18174b66ed8f31c92f4a1
  - Publicado via Claude Code com MCP Notion funcional.

### Próximos passos aprovados pelo estado atual

1. Reabrir/reiniciar uma sessão Codex para carregar as ferramentas do plugin
   Notion e publicar `docs/architecture/control-planes-report.md` no hub NAF SDK.
2. Após publicar, registrar o URL e a evidência em
   `.napse/context/sources.yaml` e marcar M0.13 como completa.
3. Sincronizar no Linear:
   - NAPSE-30: Chavess como upstream encapsulado pelo adapter Napse Core,
     `.napse/` como único contrato exposto e eval/checkpoint como operações.
   - NAPSE-34: mapa funcional das dez telas do frontend; identidade visual
     pendente das referências.
   - NAPSE-35: comandos/telas da CLI e identidade NAPSE em `@`.
4. Implementar testes mínimos do skeleton para destravar `pytest_unit` e
   `coverage_min_80_changed`.
5. Reexecutar todos os gates e criar o commit de checkpoint somente após o
   estado externo e local estarem sincronizados.

## 2026-06-04 — Handoff para Claude Code

- [x] Handoff de continuidade preparado para execução no Claude Code.
- [x] Artefato temporário criado: `C:\Users\Usuário\AppData\Local\Temp\naf-sdk-claude-code-handoff.md`.
- [x] Fontes locais canônicas relidas antes do handoff: master prompt,
  contexto de produto, arquitetura, progresso e fontes.
- [x] Lock usado apenas para checkpoint: `.napse/locks/M0.13-claude-code-handoff.lock`.
- [x] Descoberta de ferramentas nesta sessão confirmou que Notion/Linear não
  estão expostos como ferramentas MCP de escrita; publicação/sync seguem para
  o Claude Code.

## 2026-06-04 — Fechamento M0.13 (Claude Code)

### Sync externo

- [x] Relatório publicado no Notion sob hub NAF SDK.
  - URL: https://app.notion.com/p/37568944b1d18174b66ed8f31c92f4a1
- [x] NAPSE-30 atualizada no Linear: Chavess upstream, adapter, invariantes.
- [x] NAPSE-34 atualizada no Linear: mapa funcional das 10 telas.
- [x] NAPSE-35 atualizada no Linear: comandos da CLI, identidade NAPSE em @.

### Testes e gates

- [x] `tests/unit/test_naf_sdk.py` e `tests/unit/test_apps.py` criados.
- [x] `uv sync --all-packages` executado (pacotes instalados em modo dev).
- [x] Ruff format: PASS.
- [x] Ruff check: PASS.
- [x] Pyright: PASS (0 errors).
- [x] Pytest: 5 passed, 100% coverage.
- [x] Gate `pytest_unit` + `coverage_min_80_changed`: DESBLOQUEADO.

### Cache checkpoint

- [x] `progress.md` atualizado.
- [x] `sources.yaml` atualizado.
- [x] Handoff temporário removido.

## 2026-06-04 — F0: Bootstrap FastAPI + LangGraph + Docker Compose (NAPSE-9)

### Código implementado

- [x] FastAPI app com `/health` e `/ready` em `apps/naf-api/`.
- [x] Settings via `pydantic-settings` com `NAF_` env prefix.
- [x] LangGraph echo graph mínimo em `packages/naf-sdk/runtime/graph.py`.
- [x] Docker Compose com 6 serviços: naf-api, postgres, redis, qdrant, neo4j, langfuse.
- [x] Dockerfiles multi-stage para naf-api e naf-worker.
- [x] Alembic configurado com migration inicial `_health_check`.
- [x] `.env.example` template.

### Dependências adicionadas

- `naf-api`: fastapi, uvicorn, pydantic, pydantic-settings.
- `naf-sdk`: langgraph, langchain-core.
- Dev: httpx, alembic, sqlalchemy, psycopg.

### Testes

- [x] `tests/unit/test_health.py`: /health e /ready via TestClient.
- [x] `tests/unit/test_graph.py`: echo graph invoke.
- [x] 9 testes, 100% coverage.

### Gates

- [x] Ruff format: PASS.
- [x] Ruff check: PASS.
- [x] Pyright: PASS (0 errors).
- [x] Pytest: 9 passed, 100% coverage.

### CI

- [x] CI workflow atualizado: `uv sync --all-packages`, integration job habilitado.

### Decisão aplicada

- GoTrue/Supabase descartados — auth será própria.

## 2026-06-05 — F0 obs: endurecer stack Langfuse v3 no Compose (NAPSE-9)

### Problema

O serviço `langfuse` original era inválido para o Langfuse v3: apontava
`DATABASE_URL` para o banco `naf`, sem ClickHouse, Redis, S3 nem
`ENCRYPTION_KEY`. A UI nem subiria; e mesmo subindo, traces não seriam
ingeridos sem o worker.

### Mudanças aplicadas

- [x] Anchor `x-langfuse-env` com config completa do Langfuse v3 (Postgres
  dedicado, ClickHouse, Redis, S3/MinIO, `ENCRYPTION_KEY`).
- [x] Serviço `clickhouse` (banco `langfuse`) com healthcheck `wget --spider`.
- [x] Serviço `minio` + `minio-init` (cria bucket `langfuse`); healthcheck
  `mc ready local` (imagens recentes do MinIO não trazem `curl`).
- [x] **`langfuse-worker`** adicionado (`langfuse/langfuse-worker:3`) — peça
  que faltava: sem ele os eventos param no S3 e nunca chegam ao ClickHouse.
- [x] `langfuse-web` renomeado e religado às novas dependências saudáveis.
- [x] `init-db/01-create-langfuse-db.sql` cria banco `langfuse` separado do
  `naf` (montado em `/docker-entrypoint-initdb.d` do Postgres).
- [x] `.env.example`: portas de ClickHouse/MinIO + `LANGFUSE_ENCRYPTION_KEY`.
- [x] Healthchecks e image tags alinhados ao `docker-compose.yml` oficial do
  Langfuse (verificado na fonte upstream).

### Estado dos gates

- [x] `docker compose --env-file .env.example config`: **PASS** (parse válido).
- [x] **Bring-up em runtime: VERIFICADO** (2026-06-05, Docker Desktop ativo).
  `docker compose --env-file .env.example up -d --remove-orphans`:
  - postgres / redis / clickhouse / minio: **healthy**.
  - `langfuse-web` up; `langfuse-worker` up com `RestartCount=0`.
  - Worker conectou ao ClickHouse e rodou as background migrations
    (`Finished migration of traces from Postgres to Clickhouse in 762ms`;
    seguiu para observations). Sem crash.
  - Órfão `compose-langfuse-1` (serviço antigo) removido via `--remove-orphans`.
  - `naf-api` `/health` → `{"status":"ok"}`, `/ready` → `{"status":"ready"}`.

### Riscos confirmados / pendentes

- `LANGFUSE_ENCRYPTION_KEY` está como placeholder de zeros; OK só para local —
  trocar por `openssl rand -hex 32` antes de qualquer uso não-local.
- `init-db` só roda em volume `pgdata` novo. Nesta máquina o banco `langfuse`
  já existia no volume; em ambiente limpo o script o cria no primeiro init.

### Pendente

- [ ] Sincronizar nota em NAPSE-9 (observabilidade real exige worker +
  ClickHouse + S3) — próxima janela de /state-sync.

## 2026-06-05 — M0.14: Dynamic Workflows e contratos de control plane

### Código implementado

- [x] `naf_sdk.contracts` criado com contratos mínimos para `AgentSpec`,
  `WorkflowDefinition`, `WorkflowRun`, `WorkflowStep`, `ToolConnector`,
  `MemoryItem`, `Event`, `EvalManifest` e `ModelSettings`.
- [x] `naf_sdk.runtime.patterns` criado com 6 builders LangGraph:
  `classify_and_act`, `fanout_and_synthesize`, `adversarial_verification`,
  `generate_and_filter`, `tournament` e `loop_until_done`.
- [x] `napse_core.roles` criado com papéis internos de auto-construção:
  Planner, Generator, Evaluator e Fixer.
- [x] `pydantic` adicionado como dependência explícita de `naf-sdk`.

### Documentação Notion

- [x] Pacote Markdown pronto para publicação no Notion:
  `C:\Users\Usuário\AppData\Local\Temp\naf-sdk-notion-pages-dynamic-workflows.md`.
- [ ] Publicação no Notion pendente nesta sessão Codex: ferramentas
  `Notion:search/fetch/create/update` não estão expostas pelo tool registry.

### Gates

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run ruff format .`: PASS.
- [x] `uv run ruff check .`: PASS.
- [x] `uv run pyright`: PASS.
- [x] `uv run pytest -q`: PASS — 23 testes.
- [x] `uv run pytest -m "unit or not integration and not e2e and not contract and not evals" --cov --cov-report=term`: PASS — 21 testes, 97.04% coverage.

### Próximos passos

- Publicar o pacote Markdown no hub NAF SDK do Notion.
- Registrar URLs das páginas publicadas em `.napse/context/sources.yaml`.
- Implementar o próximo slice: persistence/checkpointer, eventos por etapa e
  binding LLM/OpenRouter sobre os patterns.

## Decisões aplicadas (origem: Notion + Linear)

- **Stack de dados (NAPSE-7 atualizada 2026-06-04)**: Postgres + Redis + Qdrant + Neo4j entram desde o início, cada um com função distinta. Supera a versão "pgvector-only".
- **Auth (NAPSE-8)**: Auth própria + RLS no Postgres (GoTrue/Supabase descartados).
- **Observabilidade IA (NAPSE-8)**: Langfuse é oficial. LangSmith só pode virar
  provider adicional após state-sync formal em Notion/Linear; nesta sessão não
  houve adapter direto, apenas `TraceProvider` neutro.
- **Runtime (NAPSE-20)**: camada separada. MVP = embedded simples; formalização pós-MVP.
- **Coordenação multiagente (NAPSE-6/20)**: regra de ouro — **NOF especifica · AgentCortex decide · Runtime executa.**
- **GovernanceCortex (NAPSE-5)**: nome único do plano de governança transversal. `ClinicCortex` deixa de existir como nome de plano transversal.
- **Tools e conectores**: o NAF SDK implementa contratos e mecânica genérica via MCP; WhatsApp/Evolution e outros canais são adapters posteriores.
- **Control planes**: CLI (NAPSE-35) e frontend (NAPSE-34) consomem os mesmos contratos canônicos; não carregam orquestração paralela.
- **Continuidade**: toda sessão termina com cache checkpoint obrigatório em `.napse/`.
- **Harness upstream**: Chavess fornece engine/control plane; Napse Core adapta e expõe exclusivamente `.napse/` via `naf-mcp:interna`.
- **Evals por agente**: ativação e release exigem manifesto, casos, baseline e resultado PASS próprios.
- **Dynamic workflows**: os seis padrões base inspirados em Claude Dynamic
  Workflows foram implementados em LangGraph puro, sem dependência Deep Agents.

## Pendências para `/state-sync`

- Revisar e remover ocorrências históricas de `ClinicCortex` na página Notion "Arquitetura da Empresa"; a decisão arquitetural atual já foi adicionada.
- Página NOF está vazia — precisa ser preenchida antes da Missão F8 (Agente de Gestão do Conhecimento).
- Implementar o adapter Chavess → Napse Core em NAPSE-30.

## 2026-06-06 — F0 regra: próximo agente + merge obrigatório em main

### Regra documentada

- [x] Todo agente que encerra trabalho precisa registrar `next_agent` com:
  owner, branch, missão, escopo, arquivos/áreas, gates e bloqueios.
- [x] `DONE` passa a exigir branch mergeada em `main` e push de `main`.
- [x] Falha de merge/push por conflito, autenticação, remote ausente ou proteção
  de branch encerra a sessão como **bloqueada**, com próximo agente definido.

### Aplicação ao fluxo atual

- [x] Baseline frontend Claude commitado em `claude/frontend-control-plane`:
  `1c5c146 feat(frontend): add Napse landing baseline`.
- [x] Frontend gates antes do commit:
  - `pnpm -C apps/web lint`: PASS.
  - `pnpm -C apps/web build`: PASS.
  - `rg "NAF SDK" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md`: PASS (sem matches).
- [x] Branch de regra criada: `codex/agent-completion-rules`.
- [x] Lock criada: `.napse/locks/F0-agent-completion-rules.lock`.
- [ ] Push de `claude/frontend-control-plane`: BLOCKED — remote `origin` ausente.
- [ ] Push de `codex/backend-cli-mcp-ci-memory`: BLOCKED — remote `origin` ausente.

### Próximo agente


## 2026-12-02 — Pyright timeout mock correction

- [x] Corrected only `tests/unit/test_chavess_adapter.py`: the subprocess mock now declares `timeout: float` explicitly as a keyword-only argument and passes it directly to `subprocess.TimeoutExpired`.
- The test still verifies the same behavior: a subprocess timeout is converted into `ChavessAdapterError`; no production code or runtime behavior changed.
- Previous current-head result: choreography PASS, Ruff format PASS, Ruff lint PASS, Pyright FAIL at the timeout mock; Pytest was skipped by workflow ordering.
- [ ] Re-run NAF choreography, Ruff format, Ruff lint, Pyright and unit tests after this focused correction.
- [ ] Confirm Chavess Harness CI and Napse Desktop CI on the resulting PR head.
- [ ] Keep PR #2 in draft; do not merge until all applicable gates and the user's later security chain are complete.

```yaml
next_agent:
  owner: "Claude Code"
  branch: "branch derivada de main após merge local"
  mission: "F0-frontend-control-plane"
  scope: "Continuar o control plane visual com dashboards internos, canvas e integração aos contratos apps/api/apps/mcp."
  files_or_areas:
    - "apps/web"
    - "apps/api/src/naf_api/routes/contracts.py"
    - "apps/mcp/src/naf_mcp/tools.py"
    - ".napse/context/repository-map.md"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg para impedir nomenclatura interna visível"
  blockers:
    - "Configurar remote git origin para permitir push de branches e main."
    - "Sincronizar Notion/Linear quando MCPs estiverem disponíveis."
```

## 2026-06-05 — F0: Backend/CLI/MCP/CI/memória + coordenação Claude

### Coordenação multiagente

- [x] Skill `handoff` usada para gerar handoff temporário ao Claude:
  `C:\Users\Usuário\AppData\Local\Temp\naf-sdk-claude-frontend-handoff.md`.
- [x] Checkpoint base M0.14 criado em branch
  `codex/m0.14-dynamic-workflows-checkpoint`, commit `10cd66a`.
- [x] Branch Claude criada: `claude/frontend-control-plane`.
- [x] Branch Codex ativa: `codex/backend-cli-mcp-ci-memory`.
- [x] Missões locais criadas:
  `.napse/missions/F0-backend-cli-mcp-ci-memory.md` e
  `.napse/missions/F0-frontend-control-plane.md`.
- [x] Lock Codex criada durante a sessão:
  `.napse/locks/F0-backend-cli-mcp-ci-memory.lock`.
- [x] Lock Codex removida ao final da sessão.

### Código implementado

- [x] Layout migrado para:
  `packages/{core,cli,connectors,shared,napse-core}` e
  `apps/{api,mcp,worker}`. `apps/web` permanece reservado ao Claude/frontend.
- [x] `packages/cli` criado com comando `naf` usando stdlib `argparse` e
  identidade `NAPSE` em `@`.
- [x] `packages/core/src/naf_sdk/memory` criado com interfaces:
  `MemoryService`, `MemoryRepository`, `VectorMemoryAdapter`,
  `GraphMemoryAdapter`, `SessionCache` e adapters in-memory de bootstrap.
- [x] `packages/core/src/naf_sdk/observability` criado com `TraceProvider`
  vendor-neutral; sem adapter LangSmith/Langfuse concreto neste corte.
- [x] `packages/connectors` criado com registry genérico de conectores planejados,
  sem adapters concretos WhatsApp/Evolution.
- [x] `apps/api` expõe `/v1/status`, `/v1/memory/backends`,
  `/v1/workflows/patterns` e `/v1/connectors`.
- [x] `apps/mcp` expõe descritores MCP dependency-free derivados dos operation IDs
  de `apps/api`; binding com MCP SDK real fica para slice autorizado.
- [x] Dockerfiles/compose override atualizados para o novo layout.
- [x] CI atualizado com gates de branch, mapa do repositório, contrato REST/MCP e
  smoke integration sem `|| true`.
- [x] `.napse/context/repository-map.md` criado como mapa canônico local.

### Notion e Linear

- [ ] Sincronização externa pendente nesta sessão Codex: o tool registry expôs
  apenas ferramentas de thread/automation, não operações Notion/Linear.
- [ ] Publicar no Notion as páginas pendentes de M0.14 e a atualização F0:
  PRD, Especificação Técnica, Relatório Harness/CLI/Frontend e Arquitetura da
  Empresa.
- [ ] Atualizar Linear com as missões Codex/Claude, branches, gates, arquivos
  tocados e bloqueio de Notion/Linear no Codex.

### Gates executados

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run ruff format .`: PASS.
- [x] `uv run ruff check .`: PASS.
- [x] `uv run pyright`: PASS.
- [x] `uv run pytest -q`: PASS — 42 testes.
- [x] `uv run pytest -m contract -q`: PASS — 3 testes de contrato.
- [x] `uv run pytest -m "unit or not integration and not e2e and not contract and not evals" --cov --cov-report=term`: PASS — 39 testes, 96.05% coverage.
- [x] YAML parse (`sources.yaml`, `config.yaml`, eval manifest): PASS.
- [x] `git diff --check`: PASS.

### Observações

- O warning do `fastapi.testclient` recomenda `httpx2`, mas nenhuma stack foi
  trocada porque isso exigiria autorização.
- `langsmith` aparece no ambiente como dependência transitiva do stack
  LangChain/LangGraph, não como provider direto implementado pelo NAF SDK.

## 2026-06-06 — Fechamento local: branches integradas em main

### Merges locais concluídos

- [x] `codex/backend-cli-mcp-ci-memory` mergeada em `main`:
  `14f4813 merge: codex backend cli mcp memory`.
- [x] `claude/frontend-control-plane` mergeada em `main`:
  `7c571f4 merge: claude frontend control plane`.
- [x] `codex/agent-completion-rules` mergeada em `main`:
  `18c21af merge: codex agent completion rules`.
- [x] Mapa canônico atualizado em `.napse/context/repository-map.md` com
  172 arquivos rastreados, incluindo `apps/web`.
- [x] Locks de fechamento removidas; `.napse/locks` está vazio.
- [x] Commit de checkpoint local criado:
  `624e570 chore(framework): checkpoint merged agent branches`.

### Gates finais em main

- [x] `uv sync --all-packages`: PASS.
- [x] `pnpm -C apps/web install --frozen-lockfile`: PASS.
- [x] `uv run ruff format --check .`: PASS.
- [x] `uv run ruff check .`: PASS (warning não bloqueante de escrita em
  `.ruff_cache`).
- [x] `uv run pyright`: PASS.
- [x] `uv run pytest -q`: PASS — 42 testes.
- [x] `uv run pytest -m contract -q`: PASS — 3 testes de contrato.
- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS.
- [x] `rg "NAF SDK" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md`:
  PASS — sem matches no frontend visível.
- [x] YAML parse (`sources.yaml`, `config.yaml`, eval manifest): PASS.
- [x] `git diff --check`: PASS.

### Publicação git

- [ ] `git push -u origin claude/frontend-control-plane`: BLOCKED — remote
  `origin` ausente.
- [ ] `git push -u origin codex/backend-cli-mcp-ci-memory`: BLOCKED — remote
  `origin` ausente.
- [ ] `git push -u origin codex/agent-completion-rules`: BLOCKED — remote
  `origin` ausente.
- [ ] `git push origin main`: BLOCKED — remote `origin` ausente.
- [x] Tentativas de push repetidas após o checkpoint local confirmaram o mesmo
  bloqueio: `origin` não existe neste repositório local.

### Sync externo

- [ ] Notion: BLOCKED — ferramentas de escrita Notion não foram expostas nesta
  sessão Codex.
- [ ] Linear: BLOCKED — ferramentas Linear não foram expostas nesta sessão
  Codex.

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Humano/Codex"
  branch: "main"
  mission: "F0-git-publication-unblock"
  scope: "Configurar o remote git origin, publicar main e as branches de trabalho, e então liberar Claude Code para continuar o frontend a partir de main."
  files_or_areas:
    - ".git/config"
    - ".napse/context/sources.yaml"
    - ".napse/progress.md"
    - "apps/web"
  required_gates:
    - "git remote -v"
    - "git push origin main"
    - "git push -u origin claude/frontend-control-plane"
    - "git push -u origin codex/backend-cli-mcp-ci-memory"
    - "git push -u origin codex/agent-completion-rules"
  blockers:
    - "Remote origin ausente nesta máquina."
    - "Notion/Linear sem ferramentas de escrita nesta sessão."
    - "Arquivo não rastreado infra/deploy/hostinger.env.example permanece intocado por estar fora do escopo."
```

## 2026-06-06 — Claude Code: revisão do Codex + sync externo assumido

### Revisão da última atualização do Codex

- [x] Revisadas as merges em `main` (`14f4813`, `7c571f4`, `18c21af`) e os
  checkpoints `624e570`/`f63dc4e`. Frontend (landing + login) confirmado em
  `main` via `7c571f4`.
- [x] Regra de encerramento (`5c130bc`: descrever próximo agente + done exige
  merge em `main`) confirmada como seguida pelo Codex no checkpoint.
- [x] Push de `main` permanece BLOCKED (sem remote `origin`) — segue atribuído
  ao próximo agente `F0-git-publication-unblock`.

### Sync externo (estava BLOCKED no Codex — assumido por Claude Code)

- [x] Notion: página **Napse — Design System (Frontend Control Plane)** criada
  sob o hub NAF SDK.
  `https://app.notion.com/p/37768944b1d181faadf3d83046964f31`.
- [x] Linear NAPSE-34: comentário de entrega assinado (Claude Code), status
  movido para **In Progress** e descrição corrigida (frontend agora vive em
  `apps/web`, não mais "repo separado / fora do MVP").
  Comentário `340b8005-56d4-4aa6-8189-81740b985c82`.

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-dashboard"
  scope: "Construir a página Dashboard/Visão geral (/dashboard) com o app shell (sidebar + topbar), uma página por vez, seguindo DESIGN.md. Depois: Agentes, Agenda (FullCalendar), Chat, Integrações, Workflows (canvas), Memória/Logs/Configurações."
  files_or_areas:
    - "apps/web/src/app"
    - "apps/web/src/components"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg \"NAF SDK\" apps/web/src (sem matches)"
  blockers:
    - "Push de main bloqueado: remote origin ausente (F0-git-publication-unblock)."
    - "Auth real do /login depende do endpoint de auth do Codex (mock por enquanto)."
```

## 2026-06-06 — Codex: handoff pronto para chamar next_agent

- [x] Handoff temporário criado para o próximo agente:
  `C:\Users\USURIO~2\AppData\Local\Temp\naf-sdk-next-agent-f0-frontend-dashboard.md`.
- [x] `.napse/context/sources.yaml` alinhado com `handoff.latest` apontando
  para `F0-frontend-dashboard`.
- [x] Próximo agente ativo: **Claude Code**, branch `main`, missão
  `F0-frontend-dashboard`.
- [ ] Push continua bloqueado por ausência de `origin`; não tentar publicar até
  configurar o remoto.

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-dashboard"
  scope: "Construir a página Dashboard/Visão geral (/dashboard) com app shell e dados demo, seguindo apps/web/DESIGN.md."
  files_or_areas:
    - "apps/web/src/app"
    - "apps/web/src/components"
    - "apps/web/DESIGN.md"
    - ".napse/progress.md"
    - ".napse/context/sources.yaml"
    - ".napse/context/repository-map.md"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Remote origin ausente nesta máquina; push de main permanece bloqueado."
    - "Auth real do /login depende do endpoint de auth do Codex; usar mock/demo no frontend por enquanto."
```

## 2026-06-06 — Claude Code: F0-frontend-dashboard concluída

### Entregue (`/dashboard` + app shell)

- [x] Lock `F0-frontend-dashboard` criado (`.napse/locks`, gitignored) e removido
  ao final.
- [x] **App shell**: `src/app/(app)/layout.tsx` (sidebar fixa + conteúdo rolável),
  `components/app-shell/sidebar.tsx` (nav com item ativo, itens "em breve" via
  toast, perfil no rodapé), `components/app-shell/topbar.tsx` (menu mobile via
  Sheet, busca, chip de ambiente, notificações, slot de ações),
  `components/app-shell/soon-button.tsx`.
- [x] **Navegação**: `src/lib/nav.tsx` (10 itens; só `/dashboard` ativo, demais
  marcados `soon`).
- [x] **Mocks tipados**: `src/lib/mocks/contracts.ts` (espelho TS de
  `naf_sdk.contracts.models`) + `src/lib/mocks/dashboard.ts` (agentes, execuções,
  conectores, KPIs, passos do canvas, banda de impacto).
- [x] **Página** `src/app/(app)/dashboard/page.tsx`: hero (mesh+grão+glow+agente),
  4 KPIs, canvas de orquestração (motivo node-graph), agentes ativos, execuções
  em tempo real (com estados running/succeeded/blocked/failed), integrações
  conectadas e banda de impacto.
- [x] **Canvas**: `components/dashboard/orchestration-canvas.tsx` (node-graph
  presentacional em SVG; o canvas editável usará @xyflow/react em /workflows).

### Gates (PASS)

- [x] `pnpm -C apps/web lint`: PASS (limpo).
- [x] `pnpm -C apps/web build`: PASS — 4 rotas, `/dashboard` prerenderizada
  estática (Next 16.2.7, Turbopack, output standalone).
- [x] `rg -n "NAF SDK" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md`:
  PASS — 0 matches (linguagem Napse-facing preservada).
- [x] Smoke test: `/` e `/dashboard` → HTTP 200; seções confirmadas no HTML.

### Git / publicação

- [x] Commit em `main` (somente caminhos frontend + checkpoint `.napse`).
- [ ] `git push origin main`: BLOCKED — remote `origin` ausente. Sem stack nova;
  sem alterações em backend/CLI/MCP/core.
- [~] `infra/deploy/hostinger.env.example` permanece **fora do escopo** desta
  missão (lane de deploy/CI) — segue não rastreado; entregar via task de
  finalização (#21) coordenando com a lane do Codex.

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-agents"
  scope: "Construir a página Agentes (/agents): lista + estados de eval (BLOCKED/ativação) + detalhe, reutilizando o app shell e os mocks tipados. Uma página por vez, seguindo DESIGN.md."
  files_or_areas:
    - "apps/web/src/app/(app)/agents"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Push de main bloqueado: remote origin ausente (ver F0-git-publication-unblock)."
    - "Auth real e dados reais dependem dos endpoints /v1/* do Codex; frontend usa mocks tipados."
```

## 2026-06-06 — Claude Code: F0-frontend-agents concluída

### Entregue (`/agents`)

- [x] Branch `claude/frontend-agents` a partir de `main`; lock criado e removido.
- [x] **Página Agentes** `src/app/(app)/agents/page.tsx` (Topbar + CTA "Novo
  agente" em breve) + `components/agents/agents-view.tsx` (client): 4 KPIs
  (ativos, bloqueados por eval, em teste, falhas recentes), filtro por estado de
  eval e tabela clicável.
- [x] **Estados de eval da UI** (`components/agents/eval-badge.tsx`): PASS,
  BLOCKED, SEM BASELINE, SEM MANIFESTO — **projeção derivada** dos contratos
  (`AgentSpec.evalManifestId` + `EvalManifest.status/baselinePath/lastRunId`),
  não um contrato novo (`lib/mocks/agents.ts:deriveEvalState`).
- [x] **Detalhe em Sheet** `components/agents/agent-detail.tsx` com abas
  (Contrato, Workflows, Tools, Memória, Eval); eval bloqueado/missing renderiza
  BlockedState (causa + evidência + ação) conforme DESIGN.md §9.
- [x] Mock `lib/mocks/agents.ts` (7 agentes cobrindo todos os estados de eval) +
  `lib/mocks/contracts.ts` estendido (EvalManifest, WorkflowDefinition).
- [x] `/agents` virou item ativo no `lib/nav.tsx` (removido `soon`).

### Gates (PASS)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 5 rotas, `/agents` estática.
- [x] `rg -n "NAF SDK" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md`:
  PASS — 0 matches.
- [x] Smoke: `/agents` → HTTP 200; KPIs e estados de eval confirmados no HTML.

### Git / publicação

- [x] Merge de `claude/frontend-agents` em `main`.
- [ ] `git push origin main`: BLOCKED — remote `origin` ausente.

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-agenda"
  scope: "Construir a página Agenda (/agenda) com FullCalendar (month/week/day) e eventos mock tipados, reutilizando o app shell. Uma página por vez, seguindo DESIGN.md."
  files_or_areas:
    - "apps/web/src/app/(app)/agenda"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Push de main bloqueado: remote origin ausente (ver F0-git-publication-unblock)."
    - "FullCalendar já está no lockfile; checar import de CSS no App Router (Next 16)."
```

## 2026-06-06 — Codex: F0-control-plane-contracts-agenda em andamento

### Escopo Codex

- [x] Branch criada: `codex/control-plane-contracts-agenda`.
- [x] Lock criada: `.napse/locks/F0-control-plane-contracts-agenda.lock`.
- [x] `origin` configurado: `https://github.com/Napse-Digital/Naf-Sdk.git`.
- [x] Regra nova documentada: no fechamento, Codex escreve para Claude o que
  entregou e gera a próxima missão Claude; Claude devolve no próprio output a
  próxima missão Codex.

### Implementado

- [x] Contrato canônico `AgendaEvent` + `AgendaEventStatus` criado no core para
  a página Agenda sem implementar `SchedulerSkill`.
- [x] Catálogo F0 in-memory em `naf_sdk.control_plane` com agentes, manifestos
  de eval e eventos de agenda.
- [x] REST `/v1/agents`, `/v1/evals/manifests`, `/v1/agenda/events` adicionado
  com operation IDs canônicos.
- [x] MCP descriptors adicionados: `napse_list_agents`,
  `napse_list_eval_manifests`, `napse_list_agenda_events`.
- [x] CLI adicionada: `naf agents list`, `naf eval list`, `naf agenda list`.
- [x] CI/CD via git recebeu `tools/ci/check_skill_choreography.py` para validar
  coreografia de skills, checkpoint, `next_agent` e handoff entre Codex/Claude.
- [x] Todo código novo contém comentário/docstring de responsabilidade e função.

### Gates finais

- [x] Testes focados: PASS — 27 testes.
- [x] Ruff format/check: PASS após formatação.
- [x] Pytest completo: PASS — 50 testes.
- [x] Pytest contract: PASS — 3 testes.
- [x] Pyright: PASS — 0 errors.
- [x] YAML parse (`sources.yaml`, `config.yaml`, eval manifest): PASS.
- [x] `git diff --check`: PASS.
- [x] Skill choreography gate: PASS após checkpoint.
- [x] Repository map atualizado: 190 entradas.

### Handoff para Claude

```yaml
handoff_to_peer:
  peer: "Claude Code"
  delivered: "Codex adicionou contratos/read models para agentes, evals e agenda no core, API, MCP e CLI."
  peer_next_mission: "F0-frontend-agenda"
  contract_notes:
    - "Use AgendaEvent como shape canônico da agenda."
    - "Endpoint disponível: GET /v1/agenda/events."
    - "MCP futuro: napse_list_agenda_events."
    - "CLI de inspeção: naf agenda list."
  blockers:
    - "Persistência real e SchedulerSkill seguem fora de F0."
```

### Git / publicação

- [x] Branch `codex/control-plane-contracts-agenda` mergeada em `main`:
  `merge: codex control-plane contracts agenda`.
- [x] `origin` configurado para
  `https://github.com/Napse-Digital/Naf-Sdk.git`.
- [x] Push de `main`: PASS.
- [x] Push de branches por agente/checkpoint:
  - `codex/control-plane-contracts-agenda`
  - `codex/backend-cli-mcp-ci-memory`
  - `codex/agent-completion-rules`
  - `codex/m0.14-dynamic-workflows-checkpoint`
  - `claude/frontend-control-plane`
  - `claude/frontend-agents`

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-agenda"
  scope: "Construir /agenda com FullCalendar usando o shape canônico AgendaEvent, mantendo mocks tipados enquanto dados reais ainda não são obrigatórios."
  files_or_areas:
    - "apps/web/src/app/(app)/agenda"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "SchedulerSkill e persistência real de agenda não entram em F0."
```

## 2026-06-06 — Claude Code: F0-frontend-agenda concluída (via dynamic workflow)

### Coreografia (Napse Core roles)

- [x] **Coordenador** (Claude Code): criou branch `claude/frontend-agenda` + lock,
  preparou spec a partir do contrato canônico `AgendaEvent` (Codex), revisou e fechou.
- [x] **Builder** (subagente dynamic-workflow): implementou a página `/agenda`.
- [x] **Evaluator** (Claude Code): re-rodou gates + smoke de forma independente.

### Entregue (`/agenda`)

- [x] **Calendário** `components/agenda/agenda-calendar.tsx` (FullCalendar 6:
  dayGridMonth/timeGridWeek/timeGridDay, `locale=pt-br`, legenda de status,
  detalhe do evento em `Sheet`). Tema esmeralda via overrides escopados em
  `.agenda-calendar` no `globals.css`.
- [x] **Página** `src/app/(app)/agenda/page.tsx` (Topbar + CTA "Novo evento").
- [x] **Contrato espelhado**: `AgendaEvent` + `AgendaEventStatus` em
  `lib/mocks/contracts.ts` (shape-compatível com `GET /v1/agenda/events` do Codex).
- [x] **Mock tipado** `lib/mocks/agenda.ts` (10 eventos, 5 status, semana 08–13/06).
- [x] `/agenda` virou item ativo no `lib/nav.tsx`.

### Gates (PASS — verificados pelo coordenador)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 6 rotas, `/agenda` estática.
- [x] `rg "NAF SDK" apps/web/src`: PASS — 0 matches.
- [x] Smoke: `/agenda` → HTTP 200; legenda + status renderizam.

### Git / publicação

- [x] Merge `claude/frontend-agenda` → `main`.
- [x] `origin` configurado (Codex): https://github.com/Napse-Digital/Naf-Sdk.git.

### Cruzamento Codex ↔ Claude (regra de peer handoff)

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Claude consumiu o contrato canônico AgendaEvent no frontend (/agenda com FullCalendar), além de /dashboard e /agents já em main. Mocks tipados shape-compatíveis com /v1/agenda/events, /v1/agents e /v1/evals/manifests."
  contract_notes:
    - "Frontend usa AgendaEvent/AgentSpec/EvalManifest como shapes canônicos; nenhum shape paralelo criado."
    - "Quando /v1/* estiver estável, trocar lib/mocks por client sem mudar os tipos."
  blockers:
    - "Auth real e dados reais dependem dos endpoints do Codex."

codex_next_mission:
  owner: Codex
  branch: codex/control-plane-events-audit
  mission: F0-control-plane-events-audit
  scope: "Adicionar endpoints/read models de Event/Audit para logs e histórico de execução (a página /logs do frontend consumirá), sem persistência real ou stack nova."
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-chat"
  scope: "Construir a página Chat (/chat, ref chat.png): thread central + painel de memória/contexto/integrações, reutilizando o app shell e mocks tipados. Uma página por vez, seguindo DESIGN.md."
  files_or_areas:
    - "apps/web/src/app/(app)/chat"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Chat real depende de endpoint de mensagens/streaming do Codex; usar mock por enquanto."
```

## 2026-06-06 — Claude Code: F0-frontend-chat concluída (via dynamic workflow)

### Coreografia (Napse Core roles)

- [x] **Coordenador** (Claude): branch `claude/frontend-chat` + lock, spec a partir
  de `chat.png` e da verificação do estado do Codex.
- [x] **Builder** (subagente dynamic-workflow): implementou a página `/chat`.
- [x] **Evaluator/Fixer** (Claude): re-rodou gates + smoke; corrigiu risco de
  hydration (timeZone fixo em `message-bubble.tsx`).

### Verificação do Codex

- [x] `origin/main` == local; sem commits novos do Codex desde o push anterior.
- [x] Não há contrato de chat no core → frontend usa projeção tipada
  (`lib/mocks/chat.ts`), marcada como pendente do contrato canônico.

### Entregue (`/chat`)

- [x] Layout 3 colunas: shell + thread central (balões agente/usuário, bloco
  "Plano de execução sugerido", chips de sugestão, input fixo) + painel de contexto
  à direita (agente, Memória/Contexto, Integrações via CONNECTORS, Ações em execução).
- [x] Painel de contexto: coluna fixa em xl+, `Sheet` em telas menores ("Ver contexto").
- [x] `components/chat/{chat-view,message-bubble,context-panel}.tsx` + `lib/mocks/chat.ts`.
- [x] `/chat` virou item ativo no `lib/nav.tsx`.

### Gates (PASS — verificados pelo coordenador)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 7 rotas, `/chat` estática.
- [x] `rg "NAF SDK" apps/web/src`: PASS — 0 matches.
- [x] Smoke: `/chat` → HTTP 200; thread, plano, sugestões e painel renderizam.

### Git / publicação

- [x] Merge `claude/frontend-chat` → `main` + push (origin autorizado pelo humano).

### Cruzamento Codex ↔ Claude (peer handoff)

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /chat consome projeção tipada de mensagens; /dashboard, /agents, /agenda já em main consomem AgentSpec/EvalManifest/AgendaEvent canônicos."
  contract_notes:
    - "Não existe contrato de chat no core; frontend criou projeção em lib/mocks/chat.ts (sem shape paralelo, pois nenhum existe ainda)."
    - "Trocar mock por client quando os contratos de chat existirem."
  blockers:
    - "Chat real (mensagens/streaming) depende de endpoint do Codex."

codex_next_mission:
  owner: Codex
  branch: codex/control-plane-chat-contracts
  mission: F0-control-plane-chat-contracts
  scope: "Contratos/read models Message/ChatThread/ChatTurn + endpoints /v1/chat/* (catálogo F0 in-memory), para o frontend trocar lib/mocks/chat.ts por client real. Segue pendente também F0-control-plane-events-audit para /logs."
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-integrations"
  scope: "Construir a página Integrações (/integrations, ref integracao.png): ecossistema (grafo radial), biblioteca filtrável e painel de detalhe/config, reutilizando o app shell e mocks tipados (ToolConnector). Uma página por vez, seguindo DESIGN.md."
  files_or_areas:
    - "apps/web/src/app/(app)/integrations"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Config real de conectores depende de endpoints do Codex; usar mock por enquanto."
```

## 2026-06-06 — Codex: F0-control-plane-events-audit concluída

### Escopo Codex

- [x] Branch criada: `codex/control-plane-events-audit`.
- [x] Lock criada: `.napse/locks/F0-control-plane-events-audit.lock`.
- [x] Lock da missão Codex removida ao final dos gates.
- [x] Missão local criada: `.napse/missions/F0-control-plane-events-audit.md`.
- [x] Fontes locais obrigatórias relidas: master prompt, produto, arquitetura e progresso.
- [x] Notion/Linear checados via tool registry; ferramentas callable não disponíveis nesta sessão.

### Implementado

- [x] Reuso do contrato canônico `Event`/`EventType` em `naf_sdk.contracts`, sem `AuditEvent` paralelo.
- [x] Catálogo F0 in-memory em `naf_sdk.control_plane.list_control_plane_events(event_type=None, subject_id=None, limit=50)`.
- [x] Eventos demo determinísticos cobrindo `audit`, `checkpoint`, `eval`, `tool_call` e `workflow`.
- [x] REST `GET /v1/events`, `operation_id="list_events"`, resposta `{ "events": [Event] }`.
- [x] Filtros REST: `event_type`, `subject_id`, `limit`.
- [x] MCP descriptor `napse_list_events`, `operation_id="list_events"`, superfície `interna`.
- [x] CLI `naf events list` com `--type`, `--subject-id`, `--limit` e banner `NAPSE`.
- [x] Testes unitários/contract atualizados para catálogo, API, MCP e CLI.

### Gates

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run ruff format --check .`: PASS.
- [x] `uv run ruff check .`: PASS após auto-fix de ordenação de import.
- [x] `uv run pyright`: PASS (0 errors, 0 warnings).
- [x] `uv run pytest -q`: PASS — 54 tests.
- [x] `uv run pytest -m contract -q`: PASS — 3 tests.
- [x] `tools/ci/check_skill_choreography.py`: PASS.
- [x] Merge `codex/control-plane-events-audit` → `main`: PASS (`dc9d660`).
- [x] Push `codex/control-plane-events-audit`: PASS.
- [x] Push `main`: PASS (`c8c6b74..dc9d660`).

### Observações de escopo

- [x] Nenhuma alteração frontend feita por Codex nesta missão.
- [~] Há mudanças não relacionadas em `apps/web` e `infra/deploy/` no worktree; permanecem fora do escopo e não serão commitadas por Codex.
- [~] Lock `F0-frontend-integrations.lock` pertence a outro writer/frontend e não foi removida por Codex.
- [~] Persistência real, streaming, SchedulerSkill, auth real e adapters concretos seguem fora de F0.

### Handoff para Claude

```yaml
handoff_to_peer:
  peer: "Claude Code"
  delivered: "Codex expôs o read model canônico de Event/Audit para logs: core list_control_plane_events, REST GET /v1/events, MCP napse_list_events e CLI naf events list."
  peer_next_mission: "F0-frontend-logs"
  contract_notes:
    - "Use Event como shape canônico da futura página /logs; não criar AuditEvent paralelo."
    - "Endpoint disponível: GET /v1/events?event_type=&subject_id=&limit=."
    - "MCP interno: napse_list_events, operation_id list_events, superfície interna."
    - "CLI de inspeção: naf events list --type audit --limit 5."
  blockers:
    - "Persistência real de auditoria/log operacional segue fora de F0."
    - "Notion/Linear não estavam callable nesta sessão Codex; sync externo precisa ser assumido por Claude ou sessão com MCP disponível."
```

### Próxima missão Codex pendente

```yaml
codex_next_mission:
  owner: "Codex"
  branch: "codex/control-plane-chat-contracts"
  mission: "F0-control-plane-chat-contracts"
  scope: "Contratos/read models Message/ChatThread/ChatTurn + endpoints /v1/chat/* com catálogo F0 in-memory para substituir mocks de /chat."
  blockers:
    - "Aguardar se Claude devolver outra prioridade explícita no peer handoff."
```

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-logs"
  scope: "Construir a futura página Logs (/logs) consumindo o shape canônico Event e o endpoint GET /v1/events quando a prioridade frontend chegar nessa tela."
  files_or_areas:
    - "apps/web/src/app/(app)/logs"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
    - "apps/api/src/naf_api/routes/contracts.py"
    - "apps/mcp/src/naf_mcp/tools.py"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
    - "Contrato frontend deve espelhar Event sem criar AuditEvent paralelo."
  blockers:
    - "Persistência real de eventos não existe em F0; usar read model in-memory."
    - "Notion/Linear sync externo pendente nesta sessão Codex."
```

## 2026-06-06 — Codex: F0-control-plane-chat-contracts em fechamento

### Escopo Codex

- [x] Branch criada: `codex/control-plane-chat-contracts`.
- [x] Lock criada: `.napse/locks/F0-control-plane-chat-contracts.lock`.
- [x] Lock da missão Codex removida ao final dos gates.
- [x] Missão local criada: `.napse/missions/F0-control-plane-chat-contracts.md`.
- [x] Fontes locais obrigatórias relidas: master prompt, produto, arquitetura e progresso.
- [x] Notion/Linear checados via tool registry; ferramentas callable não disponíveis nesta sessão.

### Implementado

- [x] Contratos canônicos `Message`, `ChatThread` e `ChatTurn` adicionados em `naf_sdk.contracts`.
- [x] Enums canônicos `MessageRole`, `ChatThreadStatus` e `ChatTurnStatus`.
- [x] Catálogo F0 in-memory para threads, mensagens e turns em `naf_sdk.control_plane`.
- [x] REST:
  - `GET /v1/chat/threads`, `operation_id="list_chat_threads"`;
  - `GET /v1/chat/threads/{thread_id}`, `operation_id="get_chat_thread"`;
  - `GET /v1/chat/threads/{thread_id}/turns`, `operation_id="list_chat_turns"`.
- [x] MCP descriptors:
  - `napse_list_chat_threads`;
  - `napse_get_chat_thread`;
  - `napse_list_chat_turns`.
- [x] CLI:
  - `naf chat threads`;
  - `naf chat show <thread_id>`.
- [x] Testes unitários/contract atualizados para contratos, catálogo, API, MCP e CLI.

### Gates

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run ruff format --check .`: PASS.
- [x] `uv run ruff check .`: PASS.
- [x] `uv run pyright`: PASS (0 errors, 0 warnings).
- [x] `uv run pytest -q`: PASS — 63 tests.
- [x] `uv run pytest -m contract -q`: PASS — 3 tests.
- [x] `tools/ci/check_skill_choreography.py`: PASS.
- [x] Branch `codex/control-plane-chat-contracts` apontada para o commit da missão: PASS (`0099344`).
- [x] Push `codex/control-plane-chat-contracts`: PASS.
- [x] Push `main`: PASS (`9c859e3..0099344`).

### Observações de escopo

- [x] Nenhuma alteração frontend feita por Codex nesta missão.
- [~] `docs/skills/` e `infra/deploy/` foram stageados por autorização explícita do usuário e permanecem fora do commit de chat.
- [~] Streaming, persistência real, auth real, LLM real e adapters concretos seguem fora de F0.

### Handoff para Claude

```yaml
handoff_to_peer:
  peer: "Claude Code"
  delivered: "Codex expôs contratos/read models canônicos de chat: Message, ChatThread, ChatTurn; REST /v1/chat/*; MCP napse_*chat*; CLI naf chat."
  peer_next_mission: "F0-frontend-workflows"
  contract_notes:
    - "Frontend /chat deve trocar lib/mocks/chat.ts por client usando GET /v1/chat/threads e GET /v1/chat/threads/{thread_id}."
    - "Message.role usa valores canônicos user/agent/system/tool; o mock atual user/agent já é compatível."
    - "Planos visuais ficam em Message.metadata.plan; não criar contrato paralelo PlanStep no core."
    - "Sem streaming em F0; endpoint get_chat_thread retorna thread, messages e turns em uma resposta."
    - "Antes de qualquer trabalho frontend, Claude deve operar em worktree/clone isolado do Codex."
    - "Antes de implementar /workflows, debater como usar as skills vendorizadas em docs/skills e o método de higiene de cache validada."
  blockers:
    - "Persistência real, envio de mensagem, streaming e LLM real continuam fora de F0."
    - "Notion/Linear não estavam callable nesta sessão Codex; sync externo precisa ser assumido por Claude ou sessão com MCP disponível."
    - "É proibido continuar em working tree compartilhada com Codex ativo."
    - "Não limpar caches sem validar inutilidade e dependências de continuidade."
```

### Próxima missão Codex pendente

```yaml
codex_next_mission:
  owner: "Codex"
  branch: "codex/control-plane-workflow-contracts"
  mission: "F0-control-plane-workflow-contracts"
  scope: "Aprofundar read models de WorkflowDefinition/WorkflowStep para a futura página /workflows, sem runner real ou persistência."
  blockers:
    - "Aguardar se Claude devolver outra prioridade explícita no peer handoff."
```

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-workflows"
  scope: "Antes de construir /workflows, alinhar worktree isolado, uso das skills em docs/skills e higiene de cache validada; depois implementar canvas @xyflow/react sobre WorkflowDefinition/WorkflowStep."
  files_or_areas:
    - "apps/web/src/app/(app)/workflows"
    - "apps/web/src/components/workflows"
    - "apps/web/src/lib/mocks"
    - "apps/api/src/naf_api/routes/contracts.py"
  required_gates:
    - "Verificar worktree/clone isolado de Codex antes de git switch/add/commit/merge/push."
    - "Debater e registrar método de higiene de cache: listar candidatos, validar inutilidade/derivabilidade, checar stage/dependência de outro agente, preservar em caso de dúvida."
    - "Debater quais skills vendorizadas em docs/skills entram no fluxo e quais ficam apenas como referência."
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
    - "Contrato frontend deve espelhar WorkflowDefinition/WorkflowStep sem shape paralelo."
  blockers:
    - "Não compartilhar HEAD/índice com Codex; usar git worktree ou clone separado."
    - "Cache só pode ser limpo após validação; `.napse/`, lockfiles, `.venv`, `node_modules`, baselines, checkpoints e arquivos stageados não são cache descartável."
    - "Runner real de workflow e persistência continuam fora de F0; usar read models/mocks tipados."
    - "Notion/Linear sync externo pendente nesta sessão Codex."
```

## 2026-06-06 — Regra operacional: worktree isolado por agente

### Incidente registrado

- [x] Codex e Claude Code trabalharam na mesma working tree e colidiram no HEAD/índice.
- [x] Efeitos observados: índice preparado resetado, arquivos frontend sumiram do disco ao trocar HEAD, checkpoint caiu na branch errada.
- [x] Sem perda durável: trabalho frontend recuperado de `claude/frontend-integrations` (`480fa58`) e `main` corrigido.

### Regra aplicada

- [x] `docs/prompts/NAF_SDK_MASTER_PROMPT.md` atualizado: Codex e Claude não podem operar em paralelo no mesmo checkout/HEAD/índice.
- [x] `AGENTS.md` e `CLAUDE.md` atualizados com regra curta de worktree isolado por agente.
- [x] `.napse/context/sources.yaml` atualizado com `isolated_worktree_required_per_agent: true`.

### Procedimento obrigatório daqui em diante

```yaml
worktree_isolation:
  required: true
  applies_to:
    - "Codex"
    - "Claude Code"
  rule: "Cada agente ativo usa git worktree ou clone separado; se isso não existir, um agente pausa antes do outro executar operações git."
  forbidden_when_shared:
    - "git switch"
    - "git checkout"
    - "git reset"
    - "git add"
    - "git commit"
    - "git merge"
    - "git push"
  recommended_setup:
    - "git worktree add ../naf-codex <branch-codex>"
    - "git worktree add ../naf-claude <branch-claude>"
```

### Higiene de cache validada

```yaml
cache_hygiene:
  owner: "agente principal/coordenador"
  automatic_cleanup: false
  validation_method:
    - "listar candidatos de cache"
    - "classificar cada item: derivável/descartável, build/teste, ou continuidade operacional"
    - "checar git status e índice antes de remover"
    - "checar se outro agente/worktree depende do item"
    - "preservar quando houver dúvida"
    - "registrar decisão no checkpoint quando afetar continuidade"
  common_candidates:
    - "__pycache__/"
    - ".pytest_cache/"
    - ".ruff_cache/"
    - ".mypy_cache/"
    - ".pyright/"
    - ".next/"
    - ".turbo/"
  never_delete:
    - ".napse/"
    - "lockfiles"
    - ".venv/"
    - "node_modules/"
    - "checkpoints"
    - "baselines"
    - "arquivos stageados"
```

## 2026-06-06 — Claude Code: F0-frontend-integrations concluída (via dynamic workflow)

### Incidente de árvore compartilhada (registrado)

- [!] Codex e Claude operaram a MESMA working tree em paralelo. Durante o
  fechamento do Codex (events-audit), o HEAD foi trocado para `main`, esvaziando
  os arquivos não commitados da integração no working tree.
- [x] **Sem perda real**: o trabalho ficou commitado em
  `claude/frontend-integrations` (`480fa58`), local e em `origin`. Recuperado via
  merge em `main`.
- [→] **Recomendação**: cada agente deve usar um git worktree isolado (ou clone)
  para evitar colisões de índice/working-tree e checkpoints `.napse` contendidos.

### Verificação do Codex (antes de planejar)

- [x] Li o plano `F0-control-plane-events-audit` (Event/audit para `/logs`); sem
  conflito de caminho com integrações.
- [x] Descoberto endpoint real `GET /connectors` (`list_tool_connectors`) — o mock
  do frontend espelha esse shape exato.

### Entregue (`/integrations`)

- [x] Página `src/app/(app)/integrations/page.tsx` + `components/integrations/`
  (`integrations-view`, `ecosystem-graph`, `connector-detail`) + mock
  `lib/mocks/integrations.ts`. `/integrations` ativo no `lib/nav.tsx`.
- [x] KPIs + **grafo radial do ecossistema** (node-graph, `LogoMark` central) +
  **biblioteca filtrável** (busca + categorias) + **detalhe** (coluna fixa xl /
  `Sheet` mobile).
- [x] Mock espelha o read model real `list_tool_connectors`
  (id/name/status/category/implementation_status/capabilities/surfaces) como
  superset de demo dos 4 conectores do registry.

### Git

- [x] `480fa58` (feature) recuperado e mergeado em `main`:
  `c9c9d60 merge: claude frontend integrations (/integrations)`.

### Cruzamento Codex ↔ Claude (peer handoff)

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /integrations espelha list_tool_connectors; /dashboard, /agents, /agenda, /chat já em main. Codex já publicou events-audit (1ec5cb5/dc9d660/d5746ff) para a futura /logs."
  contract_notes:
    - "Frontend usa o shape de /connectors; superset de demo até o registry crescer além dos 4 conectores."
    - "Próxima página /logs consumirá GET /v1/events (list_events) do Codex."
  blockers:
    - "Config real de conectores depende dos adapters (planned_adapter) do Codex."

codex_next_mission:
  owner: Codex
  branch: codex/control-plane-chat-contracts
  mission: F0-control-plane-chat-contracts
  scope: "Message/ChatThread/ChatTurn + /v1/chat/* para a página /chat trocar o mock por client real."
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-workflows"
  scope: "Construir a página Fluxos (/workflows, ref fluxos.png): canvas editável com @xyflow/react (paleta de blocos, nós conectados, painel de config do nó), reutilizando o app shell e mocks tipados (WorkflowDefinition/WorkflowStep). Uma página por vez, seguindo DESIGN.md."
  files_or_areas:
    - "apps/web/src/app/(app)/workflows"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Execução real de workflows depende do runtime do Codex; usar mock por enquanto."
    - "Usar git worktree isolado para evitar colisão com o Codex na mesma árvore."
```

## 2026-06-06 — Claude Code: F0-frontend-workflows concluída (worktree isolado + grill-with-docs)

### Processo (novas regras estreadas)

- [x] **Worktree isolado**: `git worktree add ../naf-sdk-web -b claude/frontend-workflows`;
  `pnpm install` no worktree; todo o trabalho fora do checkout principal (Codex livre).
- [x] **Cache auditado**: nenhum cache limpo automaticamente; `pnpm install`
  reaproveitou o store; `.napse/`, lockfiles e `node_modules` intocados.
- [x] **Skill `grill-with-docs`**: estressou o canvas contra o domínio; decisão
  registrada em `.napse/decisions/0001-workflows-canvas-pattern-driven.md` e no
  cabeçalho de `lib/mocks/workflows.ts`.

### Decisão de domínio (grill)

- [x] Canvas **pattern-driven**: topologia derivada de `WorkflowPattern` (6 builders
  do runtime); **arestas são render-only** (`deriveFlow`), nunca persistidas. Sem
  shape paralelo. Autoria de DAG livre adiada até contrato de grafo (missão Codex).

### Entregue (`/workflows`, ref fluxos.png)

- [x] 3 colunas: paleta de blocos (9 `WorkflowStepKind`) + canvas `@xyflow/react`
  (nós custom por kind, `Background`/`Controls`/`MiniMap`, `nodesConnectable=false`)
  + painel de config do nó. Topbar (Novo fluxo/Publicar/Executar teste) + KPIs.
- [x] `components/workflows/{workflows-canvas,flow-node,node-config-panel}.tsx` +
  `lib/mocks/workflows.ts` (3 fluxos em padrões diferentes + `deriveFlow`). `/workflows`
  ativo no `lib/nav.tsx`.

### Gates (PASS — verificados pelo coordenador no worktree)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — `/workflows` estática.
- [x] `rg "NAF SDK" apps/web/src`: PASS — 0 matches.

### Cruzamento Codex ↔ Claude (peer handoff)

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /workflows (pattern-driven) consome WorkflowDefinition; arestas derivadas do pattern. Demais telas em main."
  contract_notes:
    - "Existe GET /workflows/patterns; FALTA read model das definições."
    - "Decisão pattern-driven: não adicionar campo de arestas/grafo ao contrato agora."

codex_next_mission:
  owner: Codex
  branch: codex/control-plane-workflows-readmodel
  mission: F0-control-plane-workflows-readmodel
  scope: "Expor list_control_plane_workflows() + GET /workflows (list_workflows) + MCP napse_list_workflows + CLI naf workflows list, para /workflows trocar o mock por client. Sem campo de arestas (topologia = pattern). Plano: C:/Users/Usuário/AppData/Local/Temp/naf-sdk-codex-mission-workflows-readmodel.md"
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-memory"
  scope: "Construir a página Memória (/memory, ref mamoria.png): arquitetura de memória (Postgres/Redis/Qdrant/Neo4j) + busca semântica + itens, reutilizando o app shell e mocks tipados (MemoryItem/MemoryScope). Worktree isolado. Uma página por vez."
  files_or_areas:
    - "apps/web/src/app/(app)/memory"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Busca/dados reais de memória dependem dos stores do Codex; usar mock."
    - "Usar git worktree isolado (regra)."
```

## 2026-06-07 — Claude Code: F0-frontend-memory concluída (worktree isolado)

### Entregue (`/memory`, ref mamoria.png)

- [x] Worktree isolado `../naf-sdk-web` (branch `claude/frontend-memory`); cache
  auditado; checkout principal livre (Codex em worktree próprio).
- [x] KPIs + **Arquitetura de memória** (grafo radial dos 4 stores) + **Memórias
  recentes** (tabela com busca + filtro de escopo) + **Políticas de retenção** +
  **Eventos de memória** + detalhe (coluna fixa xl / Sheet).
- [x] **Espelha contratos canônicos**: `MemoryItem`/`MemoryScope` +
  `MemoryBackend` (este = espelho exato de `GET /memory/backends`/
  `list_memory_backends` do **Codex**). Timestamps com timeZone fixo (anti-hydration).
- [x] `components/memory/{memory-view,memory-architecture,memory-detail}.tsx` +
  `lib/mocks/memory.ts`; `/memory` ativo no `lib/nav.tsx`.

### Gates (PASS — verificados pelo coordenador no worktree)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 10 rotas, `/memory` estática.
- [x] `rg "NAF SDK" apps/web/src`: PASS — 0 matches.

### Backend do par (Codex) — atribuído ao Codex

- [x] `GET /memory/backends` (`list_memory_backends`) consumido como contrato da
  arquitetura — **entregue por Codex**.
- [~] **FALTA** read model de `MemoryItem` (`GET /memory/items`) — handoff abaixo.

### State-sync externo (regra nova: Notion + Linear a cada tarefa, creditando autor)

- [x] Linear NAPSE-34: entrega `/memory` assinada Claude Code + seção do que o
  Codex entregou assinada Codex.
- [x] Notion: página de progresso do control plane atualizada com as duas lanes.

### Cruzamento Codex ↔ Claude

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /memory consome MemoryBackend (list_memory_backends) e MemoryItem (mock); arquitetura 4-stores alinhada ao backend do Codex."
codex_next_mission:
  owner: Codex
  branch: codex/control-plane-memory-items
  mission: F0-control-plane-memory-items
  scope: "Expor list_control_plane_memory_items() + GET /memory/items (list_memory_items, filtros scope/source/limit) + MCP + CLI, para /memory trocar o mock por client real."
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-logs"
  scope: "Construir a página Logs/Auditoria (/logs): tabela de Event/auditoria consumindo o read model GET /v1/events (list_events) do Codex (events-audit), com filtros por tipo/subject. Worktree isolado."
  files_or_areas:
    - "apps/web/src/app/(app)/logs"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Usar git worktree isolado (regra)."
```

## 2026-06-06 — Codex: F0-control-plane-workflows-readmodel concluída

### Escopo Codex

- [x] Worktree isolado criado originalmente em
  `C:\Users\Usuário\Desktop\naf-codex-workflows-readmodel`; hoje registrado em
  `C:\Users\Usuário\Desktop\napse\napse agents\naf-codex-workflows-readmodel`.
- [x] Branch criada: `codex/control-plane-workflows-readmodel`.
- [x] Lock criada: `.napse/locks/F0-control-plane-workflows-readmodel.lock`.
- [x] Missão local criada:
  `.napse/missions/F0-control-plane-workflows-readmodel.md`.
- [x] Fontes locais obrigatórias relidas: master prompt, produto, arquitetura e
  progresso.
- [x] Notion/Linear checados via tool registry; ferramentas callable não
  disponíveis nesta sessão.

### Implementado

- [x] Read model público `list_control_plane_workflows()` em
  `naf_sdk.control_plane`, usando `WorkflowDefinition` canônico.
- [x] Catálogo F0 determinístico de workflows:
  `wf_atendimento`, `wf_vendas` e `wf_financeiro`.
- [x] REST `GET /v1/workflows`, `operation_id="list_workflows"`, resposta
  `{ "workflows": [WorkflowDefinition] }`.
- [x] MCP descriptor `napse_list_workflows`, `operation_id="list_workflows"`,
  superfície `plataforma`.
- [x] CLI `naf workflows list` com banner `NAPSE`.
- [x] Testes unitários/contract atualizados para catálogo, API, MCP e CLI.

### Decisão de contrato

- [x] `WorkflowDefinition` segue pattern-driven: o frontend deve derivar a
  topologia do canvas a partir de `WorkflowPattern`.
- [x] Nenhum campo `edges`, DAG ou grafo livre foi adicionado ao contrato.
- [x] `steps` permanece como lista/tupla de nós ordenados.

### Gates

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run ruff format --check .`: PASS após aplicar `uv run ruff format .`
  nos arquivos tocados.
- [x] `uv run ruff check .`: PASS.
- [x] `uv run pyright`: PASS (0 errors, 0 warnings).
- [x] `uv run pytest -q`: PASS — 67 tests.
- [x] `uv run pytest -m contract -q`: PASS — 4 tests.
- [x] `tools/ci/check_skill_choreography.py`: PASS.
- [x] Merge `codex/control-plane-workflows-readmodel` → `main`: PASS
  (fast-forward remoto `1ceb51c..88f34c0`).
- [x] Push `codex/control-plane-workflows-readmodel`: PASS.
- [x] Push `main`: PASS.

### Handoff para Claude

```yaml
handoff_to_peer:
  peer: "Claude Code"
  delivered: "Codex expôs o read model canônico de workflows: core list_control_plane_workflows, REST GET /v1/workflows, MCP napse_list_workflows e CLI naf workflows list."
  peer_next_mission: "F0-frontend-workflows-client"
  contract_notes:
    - "Frontend /workflows pode trocar o mock por GET /v1/workflows."
    - "Use WorkflowDefinition como shape canônico; não criar shape paralelo com edges."
    - "A topologia do canvas deve ser derivada de WorkflowPattern; steps são os nós."
    - "Endpoint disponível: GET /v1/workflows."
    - "MCP plataforma: napse_list_workflows, operation_id list_workflows."
  blockers:
    - "Runner real, execução de workflow, persistência e DAG livre continuam fora de F0."
    - "Notion/Linear não estavam callable nesta sessão Codex; sync externo precisa ser assumido por Claude ou sessão com MCP disponível."
```

### Próxima missão Codex pendente

```yaml
codex_next_mission:
  owner: "Codex"
  branch: "codex/control-plane-workflow-runs-contract"
  mission: "F0-control-plane-workflow-runs-contract"
  scope: "Quando priorizado, expor read model de WorkflowRun/status para execução observável, sem runner real ou persistência."
  blockers:
    - "Aguardar prioridade do peer/humano após o frontend consumir /v1/workflows."
```

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "claude/frontend-workflows-client"
  mission: "F0-frontend-workflows-client"
  scope: "Trocar mock de /workflows pelo client GET /v1/workflows e manter canvas pattern-driven a partir de WorkflowPattern."
  files_or_areas:
    - "apps/web/src/app/(app)/workflows"
    - "apps/web/src/components/workflows"
    - "apps/web/src/lib/mocks"
    - "apps/web/src/lib"
  required_gates:
    - "Usar worktree/clone isolado; não compartilhar HEAD/índice com Codex."
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
    - "Contrato frontend deve espelhar WorkflowDefinition/WorkflowStep sem edges paralelas."
  blockers:
    - "Execução real de workflows, runner e persistência continuam fora de F0."
    - "Cache só pode ser limpo após validação de inutilidade/derivabilidade e dependência entre worktrees."
```

## 2026-06-07 — Claude Code: F0-frontend-logs concluída (worktree isolado)

### Recado do par verificado (regra: checar next_agent antes de começar)

- [x] Lido o recado do Codex: `next_agent F0-frontend-workflows-client` (trocar
  mock de /workflows por `GET /v1/workflows`). **Enfileirado** como follow-up Claude;
  o usuário priorizou `/logs` nesta missão.
- [x] Codex publicou `workflows-readmodel` (`88f34c0`/`dc3a626`) mas **não
  sincronizou Notion/Linear** (não callable) → eu credito o Codex no fechamento.

### Entregue (`/logs` — Logs/Auditoria; sem ref de imagem, desenhado de DESIGN.md)

- [x] Worktree isolado `../naf-sdk-web` (branch `claude/frontend-logs`); cache auditado.
- [x] KPIs + busca + **filtro por `EventType`** (chips) + **tabela de eventos** +
  detalhe (coluna fixa xl / Sheet) com **payload em JSON**. Timestamps timeZone fixo.
- [x] **Consome o read model real** `GET /v1/events` (`list_events`) do **Codex**;
  `NafEvent` estendido com `payload`. `components/logs/{logs-view,event-detail}.tsx`
  + `lib/mocks/logs.ts`; `/logs` ativo no `lib/nav.tsx`.

### Gates (PASS — verificados pelo coordenador no worktree)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 13 rotas, `/logs` estática.
- [x] `rg "NAF SDK" apps/web/src`: PASS — 0 matches.

### State-sync externo (Notion + Linear, creditando autor)

- [x] Linear NAPSE-34: entrega `/logs` (Claude) + seção Codex (events-audit +
  workflows-readmodel) assinada **Codex**.
- [x] Notion: página de progresso atualizada (telas + contratos por autor).

### Cruzamento Codex ↔ Claude

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /logs consome GET /v1/events (list_events). 9 telas em main."
codex_next_mission:
  owner: Codex
  branch: codex/control-plane-events-pagination
  mission: F0-control-plane-events-pagination
  scope: "Adicionar filtro de período (since/until) + paginação (cursor/limit) a GET /v1/events para auditoria real. Pendentes também: F0-control-plane-memory-items; F0-control-plane-workflow-runs-contract (do Codex)."
```

### Próximo agente obrigatório (par Claude)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "main"
  mission: "F0-frontend-settings"
  scope: "Construir a página Configurações (/settings): workspace/perfil, ambiente, integrações/segurança e preferências, reutilizando o app shell e mocks tipados. Última tela da sequência. Worktree isolado."
  files_or_areas:
    - "apps/web/src/app/(app)/settings"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Follow-up enfileirado: F0-frontend-workflows-client (mock → GET /v1/workflows)."
    - "Usar git worktree isolado (regra)."
```

## 2026-06-07 — Codex: F2 Coding Coordinator / AI-first layer concluído

### Leitura e decisão de escopo

- [x] Fonte canônica local lida: master prompt, produto, arquitetura, progresso e snapshot `.napse/`.
- [x] Linear/Notion MCPs ficaram callable nesta sessão; sync externo feito pelo Codex.
- [x] Decisão de nomenclatura registrada: **Napse Core Coordinator** é o nome funcional do agente neste repo; **CORTEXos** é projeto paralelo sob o kernel; **Cortex engines** continuam fora do `naf sdk`.
- [x] Redundâncias evitadas:
  - `Coding Coordinator` para a camada runtime/worker.
  - `Graphify` para grafo estrutural local.
  - `NAF Memory` para memória runtime do SDK.
  - `Context pack` para pacote governado entregue ao worker/agente.

### Entregue

- [x] Worktree isolado `C:/Users/Usuário/Desktop/napse/napse agents/naf-codex-coding-agent`, branch `codex/f2-coding-agent`.
- [x] Grafo LangGraph local-first do Coding Coordinator em `packages/core/src/naf_sdk/runtime/coding_agent/graph.py`.
- [x] Wrapper do worker em `apps/worker/src/naf_worker/graphs/coding_agent/graph.py`.
- [x] Graphify local em `packages/core/src/naf_sdk/graphify/repository.py`, gerando `.napse/context/repo-graph.json` e `.napse/context/repo-understanding.json`.
- [x] Memória runtime:
  - Postgres source of truth (`PostgresMemoryStore`) + migração `infra/migrations/versions/0002_memory_items.py`.
  - Redis-shaped local cache (`InMemorySessionCache`) para sessão/locks antes do adapter Redis real.
  - Qdrant adapter HTTP em `packages/connectors/src/naf_connectors/qdrant/memory_store.py`.
  - Graphify/InMemoryGraphMemoryAdapter como fallback de graph memory antes do Neo4j real.
- [x] Quatro tipos operacionais de memória implementados no fluxo: doc, code, decision e episode.
- [x] Validação da própria memória: missões/tasks finalizadas são removidas/excluídas da memória ativa antes do retrieval.
- [x] Memória de progresso sumarizada ao fim da sessão: `.napse/memory/episodes/mission-001-coding-agent.json`.
- [x] Context pack governado: `.napse/context/context-packs/mission-001-coding-agent.json`.
- [x] Roteamento Codex/Claude:
  - Codex: core, worker, CLI, connectors, docs técnicos e a própria task em Notion/Linear.
  - Claude: frontend, handoffs de UI e a própria task em Notion/Linear.
  - Notion/Linear modelados como MCPs externos, não dependências embutidas do agente.
- [x] CLI local:
  - `naf understand repo`
  - `naf graphify repo`
  - `naf memory index`
  - `naf memory search`
  - `naf mission run`
  - `naf eval run`
  - `naf policy check`
- [x] ADRs, arquitetura e runbook adicionados:
  - `docs/adr/ADR-0006-langgraph-coding-agent.md`
  - `docs/adr/ADR-0007-semantic-memory-four-stores.md`
  - `docs/adr/ADR-0008-agent-ownership-and-nomenclature.md`
  - `docs/architecture/coding-agent-langgraph.md`
  - `docs/architecture/semantic-memory.md`
  - `docs/runbooks/run-coding-agent-local.md`

### Gates

- [x] `uv sync --all-packages`: PASS.
- [x] `uv run python -m pytest -q`: PASS — 86 testes.
- [x] `uv run ruff check .`: PASS.
- [x] `uv run ruff format --check .`: PASS.
- [x] `uv run python -m pyright`: PASS — 0 errors.
- [x] `uv run naf mission run .napse/missions/mission-001-coding-agent.yaml --root .`: PASS — `eval_passed=True`.
- [x] `uv run naf policy check --root .`: PASS.

### State-sync externo

- [x] Notion atualizado:
  - `NAF SDK — Especificação Técnica`
  - `Napse Core`
  - `Arquitetura Técnica`
- [x] Linear comentado:
  - NAPSE-30
  - NAPSE-15
  - NAPSE-14

### Cruzamento Codex ↔ Claude

```yaml
handoff_to_peer:
  peer: "Claude Code"
  delivered: "Codex entregou o Coding Coordinator local-first em LangGraph, Graphify, memória com Postgres/Qdrant/cache/grafo, validação de memória ativa e context pack governado."
  peer_next_mission: "F2-frontend-coding-agent-console"
  contract_notes:
    - "Cada agente atualiza sua própria task no Notion e no Linear quando as tools estiverem callable."
    - "Claude deve consumir os artefatos `.napse/context/context-packs/*.json`, `.napse/context/repo-graph.json` e `.napse/memory/episodes/*.json` como read-only."
    - "Não criar nomes paralelos para Cortex engines dentro deste repo; usar Napse Core Coordinator / Coding Coordinator / NAF Memory / Graphify."
    - "Se construir UI, manter em `apps/web/**` e tratar dados como mocks/read-only até Codex expor contratos REST/MCP específicos."
  blockers:
    - "Neo4j e Redis concretos ainda são adapters posteriores; fallback local está implementado."
    - "Qdrant adapter existe, mas depende de Qdrant rodando para uso real."
```

### Próxima missão Codex pendente

```yaml
codex_next_mission:
  owner: "Codex"
  branch: "codex/f2-memory-production-wiring"
  mission: "F2-memory-production-wiring"
  scope: "Adicionar adapters concretos Redis/Neo4j, conectar Postgres/Qdrant por config/env no worker e expor read models REST/MCP para context packs, memory episodes e memory validation reports."
  blockers:
    - "Requer decisão de credenciais/env locais para Postgres, Redis, Qdrant e Neo4j."
    - "Não substituir MCPs externos de Notion/Linear por dependência interna."
```

### Próximo agente obrigatório

```yaml
next_agent:
  owner: "Claude Code"
  branch: "claude/frontend-coding-agent-console"
  mission: "F2-frontend-coding-agent-console + F2-memory-production-followup"
  scope: "Construir superfície frontend read-only para visualizar status do Coding Coordinator, context packs, Graphify e memória episódica; em seguida, dar sequência técnica ao que seria o próximo Codex: wiring de Postgres/Qdrant por config/env e preparação dos contratos REST/MCP para context packs, episodes e validation reports."
  files_or_areas:
    - "apps/web/src/app/(app)/agents"
    - "apps/web/src/components"
    - "apps/web/src/lib/mocks"
  required_gates:
    - "Usar worktree/clone isolado; não compartilhar HEAD/índice com Codex."
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
    - "Tratar `.napse/context/context-packs/*.json` e `.napse/memory/episodes/*.json` como fonte read-only."
  blockers:
    - "Claude deve atualizar sua própria task no Notion/Linear quando as tools estiverem callable."
    - "Se tocar core/worker/API/MCP, manter contratos canônicos e rodar gates Python completos além dos gates web."
```

### Fechamento git pós-limite

- [x] `main` pushada com o Coding Coordinator, regra nova de state-sync por agente e remoção de `.env.example` do índice.
- [x] `.gitignore` atualizado para ignorar `*.env.example`; exemplos de env rastreados foram removidos do Git.
- [x] Worktrees Codex removidos:
  - `C:/Users/Usuário/Desktop/napse/napse agents/naf-codex-coding-agent`
  - `C:/Users/Usuário/Desktop/napse/napse agents/naf-codex-workflows-readmodel`
- [x] Branches locais antigas mergeadas removidas; localmente restam apenas `main` e `claude/frontend-coding-agent-console`.
- [x] Branch remota `claude/frontend-coding-agent-console` criada para a próxima execução do Claude.
- [x] Branches remotas antigas mergeadas removidas, exceto `codex/backend-cli-mcp-ci-memory`.
- [ ] Bloqueio remoto: `codex/backend-cli-mcp-ci-memory` não pôde ser excluída porque o GitHub ainda a trata como branch default. Ela foi forçada para o mesmo commit de `main` (`8ed2236`), mas a exclusão exige mudar a default branch no GitHub para `main`.

## 2026-06-07 — Claude Code: F0-frontend-settings concluída (última tela)

### Sessão grill-with-docs (antes do código)

- [x] Grilling resolveu 5 ramos do design e gravou docs inline:
  `apps/web/CONTEXT.md` (glossário **Workspace** = tenant; **Ambiente** à parte) e
  `.napse/decisions/0002-settings-control-plane-config.md` (ADR-0002, com link
  recíproco em ADR-0001). Plano aprovado em plan mode.

### Recado do par verificado (regra: checar next_agent antes de começar)

- [x] Recado do Codex `F0-frontend-workflows-client` permanece **enfileirado** como
  próximo do par Claude (vira `next_agent` desta missão).

### Entregue (`/settings` — Configurações; read-only; sem ref de imagem)

- [x] Worktree isolado `../naf-sdk-web` (branch `claude/frontend-settings`); lock criado;
  cache auditado; checkout principal livre para o Codex.
- [x] **Painel read-only** com **índice de seções fixo** (sticky xl+ / seletor abaixo de
  xl; scroll-spy via IntersectionObserver) e 6 seções: Workspace (projeção), Modelos &
  Provedores (defaults reais de `ModelSettings`), Dados & Observabilidade (4 stores reais
  + Langfuse), Conexões (superfícies MCP interna/plataforma + resumo de conectores),
  Acesso (Auth/RBAC "em breve"), Políticas (retenção + checkpoint).
- [x] **Bind real onde existe**, reusando `MEMORY_BACKENDS`/`RETENTION_POLICIES`
  (`lib/mocks/memory`) e `CONNECTORS` (`lib/mocks/integrations`); resto = projeção
  `pending` em `lib/mocks/settings.ts` (sem shape paralelo em `contracts.ts`).
- [x] Estados honestos (DESIGN §9); `internal_name` de `GET /v1/status` **nunca**
  renderizado; "tenant" do contrato exibido como **Workspace**.
- [x] `components/settings/{settings-view,setting-section}.tsx` + `app/(app)/settings/
  page.tsx` + `lib/mocks/settings.ts`; `/settings` ativo no `lib/nav.tsx`.
- [x] **Épico de páginas do frontend concluído** (10 telas; resta só `/orchestration`
  como `soon`).

### Gates (PASS — verificados pelo coordenador no worktree)

- [x] `pnpm -C apps/web lint`: PASS.
- [x] `pnpm -C apps/web build`: PASS — 14 rotas, `/settings` estática.
- [x] `rg "NAF SDK" apps/web/src …`: PASS — 0 matches.
- [x] Smoke: `/settings` → HTTP 200; seções (Workspace, Modelos, Observabilidade) no HTML.

### State-sync externo (Notion + Linear, creditando autor)

- [x] Linear NAPSE-34: entrega `/settings` (Claude) + seção Codex (read models
  consumidos) assinada **Codex**.
- [x] Notion: página de progresso atualizada (épico de páginas done).

### Cruzamento Codex ↔ Claude (settings)

```yaml
handoff_to_peer:
  peer: "Codex"
  delivered: "Frontend /settings read-only consome read models reais (status/memory/connectors) + projeção pending. Épico de 10 telas concluído em main."
codex_next_mission:
  owner: Codex
  branch: codex/control-plane-config-readmodel
  mission: F0-control-plane-config-readmodel
  scope: "Expor ControlPlaneConfig agregado via GET /v1/config (workspace, environment, model defaults, observability, retention, MCP surfaces); read-only, in-memory, sem auth; + MCP descriptor + CLI. Sem internal_name na resposta pública. Pendentes: F0-control-plane-events-pagination, F0-control-plane-memory-items, F0-control-plane-workflow-runs-contract."
```

### Próximo agente obrigatório (par Claude — settings)

```yaml
next_agent:
  owner: "Claude Code"
  branch: "claude/frontend-workflows-client"
  mission: "F0-frontend-workflows-client"
  scope: "Trocar o mock de /workflows pelo client real GET /v1/workflows (list_workflows), mantendo o canvas pattern-driven (topologia derivada de WorkflowPattern; sem arestas persistidas). Worktree isolado."
  files_or_areas:
    - "apps/web/src/lib/mocks/workflows.ts"
    - "apps/web/src/components/workflows"
    - "apps/web/src/app/(app)/workflows"
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "rg -n \"NAF SDK\" apps/web/src apps/web/public apps/web/README.md apps/web/DESIGN.md"
  blockers:
    - "Quando ligar o client real, manter os shapes de contracts.ts intactos."
    - "Usar git worktree isolado (regra)."
```

## 2026-06-07 — Codex: fechamento final de branches e próxima missão Claude

- [x] `main` está pushada em `origin/main` no commit `8ed2236`.
- [x] Localmente restam apenas `main` e `claude/frontend-coding-agent-console`.
- [x] Worktree ativo do Claude: `C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web`.
- [x] Worktrees Codex removidos de `C:/Users/Usuário/Desktop/napse/napse agents/`.
- [x] Branches remotas antigas mergeadas removidas, exceto `codex/backend-cli-mcp-ci-memory`.
- [ ] Bloqueio GitHub: `codex/backend-cli-mcp-ci-memory` ainda é a default branch remota; ela aponta para o mesmo commit de `main`, mas só poderá ser excluída após alterar a default branch do repositório para `main`.

```yaml
next_agent:
  owner: "Claude Code"
  branch: "claude/frontend-coding-agent-console"
  worktree: "C:/Users/Usuário/Desktop/napse/napse agents/naf-sdk-web"
  mission: "F2-frontend-coding-agent-console + F2-memory-production-followup"
  scope: "Construir a superfície read-only do Coding Coordinator e, se houver limite, continuar o wiring técnico de memória/context packs conforme gates."
  required_gates:
    - "pnpm -C apps/web lint"
    - "pnpm -C apps/web build"
    - "uv run ruff check . se tocar Python"
    - "uv run python -m pytest -q se tocar contratos/core/worker/API/MCP"
  blockers:
    - "Cada agente atualiza sua própria task no Notion e no Linear quando as tools estiverem callable."
    - "Não criar branches paralelas extras sem necessidade."
```


## 2026-12-01 — Local Platform Consolidation / MISSION-001

- [x] Branch isolada criada: `feat/napse-local-platform-consolidation`.
- [x] Importados 72 arquivos do snapshot Desktop `589358edc82bd53215b51d5a0b3411083d0f20f1` para `apps/desktop`, preservando SPEC, lockfile, serviços, UI, testes e documentação das telas.
- [x] Chavess pinado em `tooling/chavess` no commit `955bd03810764b572409bf86f80f49c11842c87a`.
- [x] Contrato Napse limpo inicializado em `.chavess/`; histórico de demo do repositório upstream não foi copiado.
- [x] Adapter Python NAF→Chavess criado com allowlist, timeout e `shell=False`; testes unitários adicionados.
- [x] Arquitetura local-only registrada: processos Napse locais; GitHub/OpenRouter/Anthropic/OpenAI como egress externo opt-in; Ollama local; Codex/Claude Code como coding runtimes locais.
- [x] CI e release do Desktop adaptados para execução a partir de `apps/desktop`.
- [ ] Executar e avaliar os gates Python e Desktop após checkout local com submodule disponível.
- [ ] Implementar as integrações ainda pendentes do Desktop e workers reais Codex/Claude Code.

```yaml
next_agent:
  owner: "Próximo agente de implementação"
  branch: "feat/napse-local-platform-consolidation"
  mission: "MISSION-001-local-platform-consolidation"
  scope: "Validar os gates do bootstrap, corrigir falhas e seguir para a integração vertical do runtime local."
  files_or_areas:
    - "packages/napse-core"
    - "apps/desktop"
    - "apps/api"
    - "apps/worker"
    - ".chavess"
  required_gates:
    - "uv run ruff format --check ."
    - "uv run ruff check ."
    - "uv run pyright"
    - "uv run pytest -m \"unit or not integration and not e2e and not contract and not evals\""
    - "pnpm run typecheck (apps/desktop)"
    - "pnpm run test (apps/desktop)"
    - "pnpm run build (apps/desktop)"
  blockers:
    - "Validar submodule privado Chavess no ambiente de checkout/CI."
    - "Aguardar resultados reais dos gates; não assumir PASS pelo commit."
```

## 2026-12-01 — CI feedback for local platform consolidation

- Desktop CI: PASS (dependency installation, typecheck, unit tests and Electron build).
- Root NAF CI: branch gate, repository-map gate, workspace sync and Chavess skill gate passed; Ruff formatting check found a formatting issue in the newly added adapter.
- Adapter formatting was corrected in the next commit; full Python lint/typecheck/test result pending CI rerun.
- PR #2 remains draft; no merge or repository archival performed.

## 2026-12-01 — Ruff feedback loop

- Root CI confirmed the initial adapter needed a Ruff-specific formatting adjustment. The exact formatter diff was retrieved from the CI job and applied to the tracked adapter.
- Temporary diagnostic CI step removed; only the normal formatting gate remains.
- Latest CI run is pending for the corrected adapter revision.

## 2026-12-01 — Consolidated CI results

- Desktop CI: PASS — package installation, typecheck, unit tests and Electron build.
- NAF CI candidate: Ruff format PASS, Ruff lint PASS, Pyright PASS (0 errors/warnings), Pytest PASS (86 selected tests, including 4 Chavess adapter tests). Ruff's import autofix was captured and the whitespace-only result is now written into source; final no-diagnostic CI rerun is pending.


## 2026-12-02 — Correção de fronteira NAF / Chavess

- Decisão consolidada: NAF é a autoridade para identidade, construção,
  capacidades, configuração, runtime, governança e memória persistente dos
  agentes.
- Chavess é uma ferramenta opcional de engenharia de software. Não é agent
  factory, não é runtime NAF e não é requisito para desenvolver, testar ou
  executar o produto.
- O diretório local .chavess/ é descartável e reconstruível. Não pode ser a
  única fonte de requisitos, decisões, identidade, capacidades ou conhecimento
  durável.
- O antigo conteúdo versionado de .chavess/ foi retirado do caminho operacional.
  Os arquivos originais continuam recuperáveis no histórico Git, commit
  3bc0a5bb9495c080fd855f48c5b6f49b3a4f6bd4. Índice: docs/engineering/archive/
  chavess-context-2026-12-02/README.md.
- Contexto canônico e histórico durável permanecem em docs/, .napse/, código,
  PRs e histórico Git.
- O adapter opcional foi corrigido para usar explicitamente
  .chavess/state.sqlite, converter timeout/falha de processo e não pressupor
  git submodule.
- Criados workflows independentes para validar o vendor e detectar mensalmente
  novos commits upstream. A atualização do vendor continua sendo revisão
  explícita por PR; não há atualização automática de código.
- Status de validação: arquivos e workflows adicionados ao branch; execução
  real dos gates e confirmação dos checks do GitHub Actions ainda pendentes.


## 2026-12-02 — Ruff lint corrections for coding runtimes

- [x] Retrieved the exact Ruff auto-fix diff from CI and applied the three import-spacing corrections in the affected runtime/test modules.
- [x] Replaced the unused `parsed.port` expression with an explicit discard assignment while preserving invalid-port rejection.
- [x] Reduced _validate_request branching by extracting workspace permission, model/egress, and credential validation helpers without changing the policy checks.
- [x] Reworded the prompt-length validation message to avoid an ambiguous en dash; retained the 1–200000 character boundary.
- [x] Split the writable-workspace error message into adjacent string literals to satisfy the configured line length without changing its text.
- [ ] Re-run NAF Ruff format, Ruff lint, Pyright and unit tests on the resulting commit.
- [ ] Re-run/confirm Chavess Harness CI and Napse Desktop CI against the resulting PR head.
- [ ] Keep PR #2 in draft; do not merge until all applicable gates and the user's later security chain are complete.

## 2026-12-02 — Exact Ruff formatting and checkpoint-gate diagnosis

- [x] Applied the exact output from Ruff 0.15.16 to `packages/core/src/naf_sdk/coding_agent/runtimes.py`; the formatter changed only the line wrapping of the writable-workspace error string.
- [x] Verified the change in commit `a633342df9791824998a700966da04bd65a7f8a0`; the temporary formatter-diagnostic workflow was removed in that same commit.
- [x] Confirmed run `46932160607` stopped at `skill choreography gate`; Ruff format, Ruff lint, Pyright and Pytest were skipped and must not be reported as passed for that run.
- Root cause of repeated checkpoint failures: on `push`, `ci.yml` builds `CI_CHANGED_FILES` with `git diff-tree ... HEAD`, which contains only the latest commit. `check_skill_choreography.py` then requires both checkpoint files in that commit whenever a relevant path changed. A checkpoint in an earlier commit does not satisfy this push gate.
- Policy distinction: the canonical operational rule says to checkpoint at session end; the current CI implementation imposes the stricter same-commit requirement on each relevant push. The implementation was not changed in this task; both checkpoints are being updated together now to satisfy it.
- This is not a Python indentation/syntax failure. Ruff's last format request was one line of string concatenation that fits the configured 100-character limit. The earlier seven Ruff lint findings were a separate set of import/logic/style diagnostics and were addressed in commit `dc09b252da4b73fff2a75890b73491ba4a00fa1d`.
- [ ] Re-run NAF Ruff format, Ruff lint, Pyright and unit tests after this checkpoint update.
- [ ] Confirm Chavess Harness CI and Napse Desktop CI on the updated PR head.
- [ ] Keep PR #2 in draft; do not merge until all applicable gates and the user's later security chain are complete.

```yaml
next_agent:
  owner: "Current implementation"
  branch: "feat/napse-local-platform-consolidation"
  mission: "MISSION-001-local-platform-consolidation"
  scope: "Validate the refactored local coding-runtime policy helpers and complete NAF, Chavess and Desktop CI gates."
  files_or_areas:
    - "packages/core/src/naf_sdk/coding_agent/runtimes.py"
    - "tests/unit/test_coding_agent_graph.py"
    - "tests/unit/test_coding_agent_runtimes.py"
    - ".napse/context/sources.yaml"
    - ".napse/progress.md"
  required_gates:
    - "uv run ruff format --check ."
    - "uv run ruff check ."
    - "uv run pyright"
    - "uv run pytest -m \"unit or not integration and not e2e and not contract and not evals\""
    - "Chavess Harness CI"
    - "Napse Desktop CI"
  blockers:
    - "Await the result of the new CI runs; do not infer PASS from a commit."
```

## 2026-12-02 — Ruff formatting for the Chavess timeout mock

- [x] Applied the required trailing-comma formatting to the multiline `fake_run` signature in `tests/unit/test_chavess_adapter.py`; the typed timeout correction and test behavior remain unchanged.
- [x] Updated both operational checkpoints in the same commit to satisfy the current push choreography gate.
- [ ] Re-run NAF Ruff format, Ruff lint, Pyright and unit tests on this commit.
- [ ] Confirm Chavess Harness CI and Napse Desktop CI on this commit.

## 2026-12-02 — Execução e medição do sprint (checkpoint)

- Escopo retomado: consolidação local do NAF SDK + Napse Desktop, com runtimes
  locais de coding agents, governança explícita de escrita/egress e validação
  independente do harness.
- Evidência de CI no HEAD `6d3cdc33849cfd1c1fb2498bd769646c9f37420d`
  (PR merge-check `5f39cf3b687d81f935c9aaa60a3f8e15995c1c24`):
  - Chavess Harness CI: PASS (typecheck, testes, build e init/audit da fixture).
  - Napse Desktop CI: PASS (quality).
  - NAF CI: FAIL no `ruff format --check`, exclusivamente em
    `tests/unit/test_chavess_adapter.py`; lint, Pyright e Pytest não executaram.
  - Integração Docker Compose: SKIPPED por dependência dos gates anteriores.
- Diagnóstico exato: Ruff 0.15.16 exige remover a vírgula final após
  `**kwargs: object` na assinatura multiline de `fake_run`. A vírgula foi
  introduzida na tentativa anterior de formatação; comportamento do teste não muda.
- Correção aplicada nesta execução; aguardando novo CI para validar format,
  lint, Pyright e testes. Não declarar sprint concluído antes dos gates.
- Estado do PR #2: aberto, draft, sem merge.
- Próximo passo: aguardar e inspecionar todos os checks do novo HEAD; corrigir
  somente falhas objetivas dentro do escopo autorizado e repetir a medição.

## 2026-12-02 — Ruff formatter diff diagnosis

- New HEAD `e3a5d702e5215b7ca2780c28cf86531acf12f4b8` was validated:
  - skill choreography: PASS;
  - Chavess Harness CI: PASS;
  - Napse Desktop CI: PASS;
  - NAF Ruff format: FAIL on `tests/unit/test_chavess_adapter.py`;
  - Ruff lint, Pyright and Pytest: skipped because format gate failed.
- Run: `46938909712`; exact failure: Ruff 0.15.16 reports that the test file would be reformatted. The previous comma-only adjustment did not resolve it.
- Next diagnostic: temporarily add Ruff's `--diff` output to the existing format check so CI exposes the exact formatter patch. This is diagnostic only and must be reverted after applying the formatter's output.
- Sprint remains IN_PROGRESS; no percentage claimed. Do not treat skipped tests as passed.

## 2026-12-02 — Ruff formatter correction and diagnostic cleanup

- The diagnostic-only CI change adding `--diff` was not triggered for the workflow-only commit; no formatter output was claimed from it.
- Applied the Black/Ruff multiline layout to the timeout mock signature: one parameter per line with a trailing comma, retaining the explicit keyword-only timeout and unchanged test behavior.
- Reverted the temporary CI diagnostic flag; the canonical format gate is restored to `ruff format --check .`.
- Awaiting CI on this code-changing commit. If Ruff still rejects the file, stop and obtain a formatter-produced diff rather than guessing again.
- Sprint remains IN_PROGRESS; lint, Pyright and Pytest must be evidenced on the current HEAD.


## 2026-12-02 — CI NAF no HEAD f1ad285 e correção do stack S3

- Execução real no HEAD `f1ad285013222721ed072a55ec7b74197b25fec0`: NAF CI run `46949127256`.
- Gates concluídos com PASS: branch gate, repository-map gate, skill choreography, Ruff format, Ruff lint, Pyright, testes unitários e contrato REST ↔ MCP.
- Chavess Harness CI run `46949127159`: PASS em typecheck, testes, build e inicialização/auditoria da fixture.
- Único bloqueio no run NAF: `integration (docker compose)`, durante o pull da imagem `minio/mc`; Docker Hub responde `pull access denied`. O smoke de API foi skipped porque a stack não iniciou.
- Diagnóstico confirmado: as imagens Community `minio/minio` e `minio/mc` não estão mais disponíveis no Docker Hub. Substituição aplicada na stack por PGSTY SILO + PGSTY MC, versões fixadas em `RELEASE.2026-11-12T00-00-00Z`. O serviço mantém o alias de rede `minio` para não alterar os endpoints S3 consumidores; healthcheck passa a usar endpoint HTTP.
- A alteração foi feita diretamente na branch remota via GitHub API; não depende de clone local do usuário.
- [ ] Aguardar novo CI no commit desta correção. Só declarar integração PASS após Compose iniciar todos os serviços e o smoke `/health` da API passar.
- Sprint continua IN_PROGRESS; não atribuir percentual até reconciliar todos os critérios de aceitação da missão.

## 2026-12-02 — Ruff exact formatting and temporary workflow cleanup

- [x] Executed Ruff 0.15.16 in GitHub Actions against `packages/core/src/naf_sdk/coding_agent/runtimes.py`; formatter workflow run `46963887302` completed successfully.
- [x] Formatter output was committed as `fa456f32119770caa19b7810ef1bb5bf9eb400cc`.
- [x] Removed the one-time workflow `.github/workflows/ruff-format-once.yml` in cleanup commit `ea9f63a0ad4ea006610f01e21e9c8324c13e5725`; the diagnostic workflow is not intended to remain in the repository.
- [x] Confirmed NAF push run `46964035719` stopped at skill choreography because the cleanup commit changed a relevant workflow path without co-committing both checkpoint files.
- Ruff format, Ruff lint, Pyright and unit tests were **not executed** in run `46964035719`; they are not marked PASS.
- [ ] Rerun the NAF push and pull-request gates after this checkpoint pair is committed.
- [ ] Confirm Chavess Harness CI and Napse Desktop CI on the updated PR head.
- Sprint remains **IN_PROGRESS**. PR #2 remains open and draft; no merge is authorized by this checkpoint.

## 2026-12-02 — Corrigir bootstrap de object storage no Compose

- [x] Confirmado o papel do MinIO/SILO: armazenamento de objetos S3 compatível usado pelo Langfuse para uploads de eventos e mídia; não é datastore de memória do NAF.
- [x] Mantido o servidor `minio` e o inicializador `minio-init` com bucket `langfuse`.
- [x] Adicionada dependência `service_completed_successfully` para Langfuse Web e Worker.
- [x] Ajustado o CI para iniciar o grafo completo e aguardar separadamente os nove serviços persistentes, sem tratar `minio-init` (one-shot) como daemon.
- [ ] Confirmar bring-up completo e healthchecks no CI.
- Commit do código: `218e3840b0bf186d2d9d2ba3c6dd474ed13f3c1e`.
