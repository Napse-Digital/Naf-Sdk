# NAF SDK — Progress Snapshot

Atualizado em 2026-12-03.

Este arquivo é o snapshot operacional. O histórico detalhado permanece no Git, PRs e trackers externos quando acessíveis. Não usar este arquivo como diário acumulado.

## Estado atual

- Repositório canônico: `Napse-Digital/Naf-Sdk`.
- Branch canônica: `main`.
- HEAD remoto confirmado em `main`: `f3b6f4c253b399e5c5bcfe127b183d61d0a4d423` (PR #13 integrada; F4.3 Task 3.1 concluída).
- Branch de implementação atual: `feat/f4.3-workflow-compiler` (F4.3 / Task 3.2).
- O estado de worktrees, alterações não commitadas e arquivos locais não rastreados não pode ser inferido pelo GitHub remoto; verificar localmente antes de abrir uma nova lane.
- Chavess: vendor pinado em `tooling/chavess/`; `.chavess/` é estado operacional local, ignorado e descartável.
- `.napse/` é o contrato durável de missões, decisões, progresso e fontes do NAF.
- `CORTEXos`, MemoryCortex, AgentCortex e FlowCortex são projetos externos a este repositório.

## Regras operacionais

- Plan mode antes de implementação.
- Um escritor por task; usar locks em `.napse/locks/`.
- Codex/Claude em worktrees separados somente após inspecionar `git worktree list`.
- Não apagar arquivos locais não rastreados sem classificar antes; nunca executar `git clean -fd` de forma indiscriminada.
- Cada agente atualiza a própria task no Notion/Linear quando as integrações estiverem disponíveis.
- Notion/Linear externos não são substituídos por `.chavess/`; não inventar IDs nem afirmar sincronização sem read-back.
- Missões/tarefas finalizadas saem da fila ativa do Chavess; decisões/evidências essenciais permanecem em `.napse/`, docs e Git.
- Cache em `.napse/context/*`, `.napse/memory/*` e `.chavess/` deve ser regenerável, quando aplicável.

## Entregas fechadas

- Consolidação da plataforma local (PR #2) integrada em `main`.
- F4.1 / Task 1.1 integrada em `main` via PR #3 (squash `b857c938acb69fcc5111b9de9fa9d59ef17d7c9e`); CI completo, contract REST↔MCP, Docker Compose e Chavess Harness passaram.
- F4.1 / Task 1.2 integrada em `main` via PR #4 (squash `8ef9374bee40dfa8884b245105c01499a24cd5c6`); CI completo, contract REST↔MCP e Docker Compose passaram.
- F4.1 / Task 1.3 integrada em `main` via PR #5 (squash `f8dc35df42defd528a6bd2ef19a7a2cb2416dad8`); CI completo, contract REST↔MCP e Docker Compose passaram.
- F4.1 / Task 1.4 integrada em `main` via PR #6 (squash `ac7d7ca85f02ba075454279785d24c9404b19b60`); CI completo, contract REST↔MCP e Docker Compose passaram; F4.1 concluída.
- F4.2 / Task 2.1 ContextSkill integrada em `main` via PR #7 (`e7c434b`); tenant/scope/trust, state allowlist e sanitização cobertos.
- F4.2 / Task 2.2 MemorySkill integrada em `main` via PR #8 (`2575c128`); CI PR run `47107958669` e pós-merge `47108574155` passaram em todos os gates.
- F4.2 / Task 2.3 SearchSkill integrada em `main` via PR #9 (`6a23260`); PR run `47111682320` e pós-merge `47112228887` passaram em todos os gates.
- F4.2 / Task 2.4 PolicySkill integrada em `main` via PR #10 (`a098cf7`); PR run `47120948773` e pós-merge `47121563766` passaram em todos os gates.
- F4.2 / Task 2.5 AuditSkill integrada em `main` via PR #11 (`66ccd1f`); run `47127349502` passou em Ruff, Pyright, unit, REST↔MCP, Docker Compose, API health e Postgres EventStore/RLS.
- F4.2 / Task 2.6 ToolingSkill integrada em `main` via PR #12 (squash `652fb6f`); CI run `47174444068` passou em Ruff format/lint, Pyright, unit, REST↔MCP, Docker Compose, API health e Postgres EventStore/RLS. F4.2 concluída (6/6).
- Chavess vendorizado em `tooling/chavess/` no commit de upstream registrado em `.napse/context/sources.yaml`; uso opcional e especializado em engenharia.
- Desktop importado em `apps/desktop` como control plane Electron local.
- Fronteira local-first: sem execução hospedada Napse e sem fallback silencioso local→cloud.
- Compose da plataforma validado em pós-merge: serviços persistentes healthy, bootstrap MinIO concluído antes do Langfuse, healthcheck HTTP da NAF API e smoke externo de `/health`.
- NAF CI, Chavess Harness CI e Desktop CI pós-merge passaram no ciclo da PR #2; SHAs e runs ficam em `.napse/context/sources.yaml`.
- F2 NAF Memory: serviços Postgres/Qdrant/Redis/Neo4j, factories/adapters, context pack, RLS e surfaces de leitura materializados.
- F3 NAF Memory: embeddings determinísticos/configuráveis, hybrid search relacional+vetorial+grafo, uso de Redis/Neo4j e testes de integração dos stores.
- Seis builders LangGraph pattern-driven e contratos read-only de workflow já existem.

## F4 — Agent Workflow & Skills Engine

### Rebaseline F4.0

- [x] Conferido o HEAD remoto de `main`: `df0b144a7854a66de45ef21a932091366f6db4a9`.
- [x] Confirmada a fronteira `.napse/` durável versus `.chavess/` operacional/descartável.
- [x] Inspecionados contratos `WorkflowDefinition/Run/Step`, seis patterns, MemoryStore, hybrid_search, context_pack, policies, API read models e worker/CLI existentes.
- [x] Decomposto o macro-sprint em cinco missões com menos de dez tasks cada.
- [x] Registrada a decisão arquitetural F4 em `.napse/decisions/0003-f4-skills-workflow-boundaries.md`.
- [ ] Inspecionar no PC: `git worktree list`, `git status --short --branch` e divergência da branch local antes de reutilizá-la.
- [ ] Classificar/remover somente arquivos temporários comprovadamente descartáveis; não executar limpeza global sem inspeção.
- [ ] Registrar as cinco missões e tasks no SQLite local do Chavess. A conexão remota não expõe o filesystem ou `.chavess/state.sqlite`; nenhum registro local foi falsamente declarado.
- [ ] Sincronizar Notion/Linear. Páginas Notion canônicas retornaram `NOT_FOUND` e a ferramenta Linear não está disponível nesta sessão; não foram feitas escritas externas.

### Missões e sequência

| Missão | Escopo | Tasks | Status |
|---|---|---:|---|
| [F4.1 Skill Contract e Registry](F4.1-skill-contract-and-registry.md) | Interfaces, schemas, registry, contexto e erros | 4 | COMPLETED |
| [F4.2 Seis SDK Skills](F4.2-six-core-skills.md) | Context, Memory, Search, Policy, Audit, Tooling | 6 | COMPLETED |
| [F4.3 Workflow Compiler e Runner](F4.3-workflow-compiler-runner.md) | RAG tipado, compilation, lifecycle, DI | 4 | IN_PROGRESS |
| [F4.4 Persistência e Superfícies](F4.4-persistence-and-surfaces.md) | Postgres, API, consulta, MCP, CLI | 5 | PLANNED |
| [F4.5 Integração e Validação](F4.5-integration-and-validation.md) | Worker, matriz 6×6, resiliência, frontend, gates | 5 | PLANNED |

**Total planejado:** 24 tasks técnicas em 5 missões. F4.1 (4/4) e F4.2 (6/6) estão concluídas e integradas em `main` via PRs #3–#12; F4.3 / Task 3.1 foi integrada pela PR #13 (`f3b6f4c`), com CI completo; Task 3.2 está ativa na branch `feat/f4.3-workflow-compiler`; F4.4–F4.5 permanecem planejadas.

- F4.3 / Task 3.1 — Retrieval/RAG tipado em `WorkflowDefinition` concluído e integrado pela PR #13 (squash `f3b6f4c253b399e5c5bcfe127b183d61d0a4d423`). CI `47177455488` passou em todos os gates, incluindo Docker Compose, API health e Postgres EventStore/RLS.
- F4.3 / Task 3.2 — `WorkflowCompiler` implementado em `runtime/compiler.py`, reutilizando os seis builders existentes e adapters injetados; testes dos seis patterns e erros de validação adicionados. Validação CI pendente.

### Próximo passo

F4.3 / Task 3.2 — validar o compiler pattern-driven implementado na branch `feat/f4.3-workflow-compiler`; corrigir gates se necessário e só então integrar. Task 3.1 está integrada. O preflight local de worktrees/dirty tree permanece pendente; execução usa branch remota isolada e não altera worktrees locais.

## Fronteiras de skills e memórias

- SDK Skills runtime ficam em `packages/core/src/naf_sdk/skills/`.
- `packages/napse-core` permanece build-time/harness integration; não é o local das seis SDK Skills.
- `MemorySkill` usa NAF Memory existente e mantém memória curta/checkpoints separados de MemoryItems de longo prazo.
- `SearchSkill` usa `hybrid_search()`, sem pipeline vetorial paralelo.
- `PolicySkill` estende o caminho de policies existente; não cria segundo policy engine.
- `AuditSkill` persiste Events localmente e integra LangSmith tracing apenas opt-in.
- Chavess coordena trabalho de engenharia, não executa skills NAF em produção.

## Fontes e estado externo

- Fonte local canônica: `.napse/context/sources.yaml`.
- Acessos Notion às páginas canônicas registradas no snapshot falharam com `NOT_FOUND` nesta sessão.
- Nenhuma integração Linear foi disponibilizada; status de issues permanece não verificado.
- O GitHub remoto foi usado para inspeção e preparação da documentação, não para inspecionar worktrees locais.

## Next agent

```yaml
next_agent:
  owner: "unassigned — executor selected explicitly by the user"
  branch: "feat/f4.3-workflow-compiler"
  worktree: "pending local preflight; choose an unused path after git worktree list"
  mission: "F4.3-workflow-compiler-runner"
  scope: "F4.1, F4.2 and F4.3 Task 3.1 are integrated in main. Implement only F4.3 Task 3.2: pattern-driven compiler reusing the six existing LangGraph builders, injected skill/adapter mapping for WorkflowStepKind, validation of unsupported combinations, and topology derived from WorkflowPattern. Do not implement parallel builders or editable persisted DAG edges."
  required_gates:
    - "git worktree list"
    - "git status --short --branch"
    - "git log --left-right --oneline main...<local-branch>"
    - "uv sync --all-packages"
    - "uv run ruff check ."
    - "uv run ruff format --check ."
    - "uv run python -m pyright"
    - "uv run python -m pytest -q"
    - "coverage >= 80% for changed code"
  blockers:
    - "Do not reuse claude/frontend-coding-agent-console without local diff/worktree inspection."
    - "Notion/Linear status sync requires working connector access; do not fabricate external success."
    - "Chavess operational registration requires local .chavess/state.sqlite."
```


## M0.15 — Deep Agents Adoption (2026-12-08)

- Business decision authorized: adopt Deep Agents as the standard NAF agent harness.
- Planning method followed: verified research → blueprint → requirements → design → tasks → validation.
- Specification: `docs/architecture/deep-agents-migration/`.
- Mission: `.napse/missions/M0.15-deep-agents-adoption.md`.
- ADR-0009 records adoption and supersedes the Deep Agents deferral in ADR-0006; LangGraph deterministic workflows remain.
- GitHub Issues: #19 (cleanup/runtime boundary), #20 (Deep Agents runtime integration). Notion canonical pages were not discoverable and Linear is not connected. GitHub Issues #19/#20 are provisional tracking artifacts only; no Notion/Linear sync is claimed.
- Baseline: `main` at `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`. The remote default branch `codex/backend-cli-mcp-ci-memory` is 91 commits behind and diverged; migration branches are based explicitly on `main`.
- Branch A: `refactor/deep-agents-cleanup` — planning artifacts, baseline inventory and runtime-boundary work.
- Branch B: `feat/deep-agents-runtime` — created from Branch A planning commit `0f535436c8efe923c219ef724d841bdd56b5730a`; merge/rebase the completed Branch A into it before implementation.
- Traceability check: 19 requirements, 43 acceptance criteria, 43 mapped to 16 implementation tasks; no missing or invalid references.
- Current implementation status: planning and decision artifacts committed; no runtime code, dependency or Chavess source has been changed yet.
- Local worktree preflight and full CI execution remain pending because this session has remote GitHub access only. Draft PR #21 has no CI run: the existing workflow triggers only on push to main or manual dispatch and has no pull_request trigger.

### Next agent — Branch A

- Owner: assigned backend executor.
- Branch: `refactor/deep-agents-cleanup`.
- Mission: complete local preflight, characterize current runtime, define minimal NAF Runtime Contract, add tests and capability inventory.
- Gates: worktree/status preflight; uv sync; Ruff; Pyright; pytest; changed-code coverage; full CI.
- Blockers: no local filesystem/worktree access in this session; do not remove Chavess without equivalence evidence; do not enable host shell or silent cloud fallback.
