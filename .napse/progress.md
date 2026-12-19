# NAF SDK — Progress Snapshot

Atualizado em 2026-12-18.

Este arquivo é o snapshot operacional. O estado canônico de trabalho, decisões e histórico permanece no GitHub: documentação, ADRs, Issues e Pull Requests. Não usar este arquivo como diário acumulado.

## Estado atual

- Repositório canônico: `Napse-Digital/Naf-Sdk`.
- Branch canônica: `main`.
- HEAD confirmado em `main`: `785a9fffffeddd4b194133f7fe89ad1e03905aa5` (PR #26 lifecycle integrada em 2026-12-19 UTC / 2026-12-18 São Paulo).
- Branch remota ativa desta sessão: `chore/repository-branch-cleanup` (PR #28); inventário local/worktrees segue não verificado por falta de checkout local. `feat/deep-agents-runtime` permanece separada e referenciada pelo Issue #20.
- O estado de worktrees, alterações não commitadas e arquivos locais não rastreados não pode ser inferido pelo GitHub remoto; verificar localmente antes de abrir uma nova lane.
- Chavess: vendor pinado em `tooling/chavess/`; `.chavess/` é estado operacional local, ignorado e descartável.
- `.napse/` é o contrato durável de missões, decisões, progresso e fontes do NAF.
- `CORTEXos`, MemoryCortex, AgentCortex e FlowCortex são projetos externos a este repositório.

## Regras operacionais

- Plan mode antes de implementação.
- Um escritor por task; usar locks em `.napse/locks/`.
- Codex/Claude em worktrees separados somente após inspecionar `git worktree list`.
- Não apagar arquivos locais não rastreados sem classificar antes; nunca executar `git clean -fd` de forma indiscriminada.
- Cada agente atualiza a GitHub Issue atribuída e mantém o checkpoint versionado alinhado ao estado real.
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

### Missões e sequência

| Missão | Escopo | Tasks | Status |
|---|---|---:|---|
| [F4.1 Skill Contract e Registry](F4.1-skill-contract-and-registry.md) | Interfaces, schemas, registry, contexto e erros | 4 | COMPLETED |
| [F4.2 Seis SDK Skills](F4.2-six-core-skills.md) | Context, Memory, Search, Policy, Audit, Tooling | 6 | COMPLETED |
| [F4.3 Workflow Compiler e Runner](F4.3-workflow-compiler-runner.md) | RAG tipado, compilation, lifecycle, DI | 4 | IN_PROGRESS |
| [F4.4 Persistência e Superfícies](F4.4-persistence-and-surfaces.md) | Postgres, API, consulta, MCP, CLI | 5 | PLANNED |
| [F4.5 Integração e Validação](F4.5-integration-and-validation.md) | Worker, matriz 6×6, resiliência, frontend, gates | 5 | PLANNED |

**Total planejado:** 24 tasks técnicas em 5 missões. F4.1 (4/4) e F4.2 (6/6) estão concluídas e integradas em `main` via PRs #3–#12; F4.3 / Tasks 3.1–3.3 estão integradas em `main` pelas PRs #13, #14 e #26. Task 3.4 está implementada na branch `feat/f4.3-task-3.4-deterministic-di`, PR #30 aberta para revisão/merge; CI remoto completo passou (289 testes, 85,90% de cobertura). F4.4–F4.5 permanecem planejadas.

- F4.3 / Task 3.1 — Retrieval/RAG tipado em `WorkflowDefinition` concluído e integrado pela PR #13 (squash `f3b6f4c253b399e5c5bcfe127b183d61d0a4d423`). CI `47177455488` passou em todos os gates, incluindo Docker Compose, API health e Postgres EventStore/RLS.
- F4.3 / Task 3.2 — `WorkflowCompiler` implementado em `runtime/compiler.py`, reutilizando os seis builders existentes e adapters injetados; PR #14 integrada em `main` em 2026-12-06, CI `48185779023` passou.
- F4.3 / Task 3.3 — `WorkflowStepRun` e lifecycle determinístico integrados pela PR #26 (merge `021f5e4539a03cf410ba24cea3f3ee672b0e10af`). PR CI `50416521272` e push pós-merge `50417238222` passaram; recovery após restart e idempotência de side effects continuam no escopo de F4.4/F4.5.
- F4.3 / Task 3.4 — DI determinística implementada na PR #30: `Clock`/`SystemClock`, injeção de clock em SkillInvoker/Policy/Audit/Tooling, retry e checkpointer nos seis builders LangGraph, factories de fakes sem egress e E2E dos seis padrões. CI `50424109108` passou em todos os gates: Ruff, Pyright, 289 unit tests (9 deselected), cobertura 85,90%, REST↔MCP e Docker Compose com API health + PostgreSQL EventStore/RLS. PR está aberta e pronta para revisão, ainda não mergeada. Checkpoint recovery é em memória/no mesmo processo; durabilidade pós-restart e idempotência de side effects seguem em F4.4/F4.5.
- Repository cleanup — issue #27 / PR #28 implementa cleanup conservador de branches, com planner test-first, bloqueios para PRs/issues abertas, default/canonical/protected branches e validação do SHA antes de excluir. CI `50419399691` passou: 274 testes, 85.82% coverage, contrato REST↔MCP e Docker Compose/API/Postgres RLS. Workflow dispara em push para `main`; ainda não apagou branches até ser mergeada.
- GitHub Actions Project #1 — run `50417390292` falhou ao resolver ProjectV2 #1. A workflow `add-to-project.yml` só existe na branch default antiga e o Project token/URL precisa de correção de acesso/configuração; nenhuma credencial foi exposta.

### Próximo passo

PR #30 (F4.3 Task 3.4) aguarda revisão/merge após CI integralmente verde. Após integração, a próxima fase é F4.4 persistência/API/MCP/CLI; F4.5 worker/resiliência/integração vem depois. Deep Agents adoption permanece separada nas Issues #19/#20.

## Desktop consolidation — 2026-12-08

- PR #25 foi mergeada em `Napse-Digital/Naf-Sdk`; commit de integração: `883d30b9aaed79c60b2919bf63c7fc92c74c0026`.
- Incrementos migrados de `Napse-Digital/napse-digital-desktop`: PR #3 (SDLC/quality baseline), PR #5 (GitHub Device Flow) e PR #6 (NAF intake preview bridge).
- PRs de origem #3, #5 e #6 foram fechadas como superseded; branches de origem ainda existem e precisam de exclusão separada.
- Desktop CI run `48184769087` passou: pnpm install congelado, typecheck, testes unitários e build Electron.
- NAF PR CI run `48184769039` passou: Ruff, Pyright, unit, REST↔MCP, Docker Compose, API health e Postgres EventStore/RLS.
- GitHub Device Flow e listagem de repositórios por instalação estão migrados; não foi executada autenticação OAuth real.
- Intake Desktop permanece preview-only. O endpoint NAF `POST /v1/intake/preview` não existe no `main` atual; integração ponta a ponta permanece pendente.
- Este checkpoint atualiza em conjunto `.napse/progress.md` e `.napse/context/sources.yaml`, conforme exigido pelo gate de push do NAF.

## Fronteiras de skills e memórias

- SDK Skills runtime ficam em `packages/core/src/naf_sdk/skills/`.
- `packages/napse-core` permanece build-time/harness integration; não é o local das seis SDK Skills.
- `MemorySkill` usa NAF Memory existente e mantém memória curta/checkpoints separados de MemoryItems de longo prazo.
- `SearchSkill` usa `hybrid_search()`, sem pipeline vetorial paralelo.
- `PolicySkill` estende o caminho de policies existente; não cria segundo policy engine.
- `AuditSkill` persiste Events localmente e integra LangSmith tracing apenas opt-in.
- Chavess coordena trabalho de engenharia, não executa skills NAF em produção.

## Fontes

- O GitHub do repositório mantém as especificações, ADRs, código, testes, Issues e Pull Requests canônicos.
- `.napse/context/sources.yaml` registra referências e estado de continuidade.
- O estado de worktrees e alterações locais exige preflight na máquina de desenvolvimento.

## Next agent

```yaml
next_agent:
  owner: "unassigned — executor selected explicitly by the user"
  branch: "to be created after local preflight"
  worktree: "remote implementation only until local git worktree list/status can be inspected"
  mission: "F4.3-workflow-compiler-runner"
  scope: "Implement F4.3 Task 3.4 deterministic dependency injection test-first: injected factories for skills, model, retriever/vector/graph, policy, audit, tool connectors, clock and checkpointer; prove execution without LLM credentials or external egress and cover retry, timeout, policy block, adapter failure, checkpoint recovery and one deterministic E2E per existing pattern. Then proceed in dependency order through F4.4 persistence/API/MCP/CLI and F4.5 worker, idempotency, integration and frontend contract wiring. Keep Deep Agents adoption (#19/#20) as a separate workstream; preserve the six LangGraph patterns and do not remove Chavess without capability equivalence."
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
    - "Chavess operational registration requires local .chavess/state.sqlite."
```


## M0.15 — Deep Agents Adoption (2026-12-08)

- Business decision authorized: adopt Deep Agents as the standard NAF agent harness.
- Planning method followed: verified research → blueprint → requirements → design → tasks → validation.
- Specification: `docs/architecture/deep-agents-migration/`.
- Mission: `.napse/missions/M0.15-deep-agents-adoption.md`.
- ADR-0009 records adoption and supersedes the Deep Agents deferral in ADR-0006; LangGraph deterministic workflows remain.
- GitHub Issues #19 (runtime boundary) and #20 (Deep Agents integration) track the two workstreams.
- Baseline: `main` at `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`. The remote default branch `codex/backend-cli-mcp-ci-memory` is 91 commits behind and diverged; migration branches are based explicitly on `main`.
- Branch A: `refactor/deep-agents-cleanup` — planning artifacts, baseline inventory and runtime-boundary work.
- Branch B: `feat/deep-agents-runtime` — created from Branch A planning commit `0f535436c8efe923c219ef724d841bdd56b5730a`; merge/rebase the completed Branch A into it before implementation.
- Traceability check: 19 requirements, 43 acceptance criteria, 43 mapped to 16 implementation tasks; no missing or invalid references.
- Current implementation status: repository source rules and coding-agent GitHub task routing are integrated; the Deep Agents dependency, adapter, compatible `uv.lock` and sandbox are not implemented.
- Local worktree preflight still requires a local shell. Full PR CI passed for PRs #21 and #22; the post-merge push gate is being revalidated after this checkpoint refresh.

### Next agent — Deep Agents runtime

- Owner: assigned backend executor.
- Branch: `feat/deep-agents-runtime`.
- Mission: characterize current execution lifecycle, resolve and lock the Deep Agents dependency set, implement a secure NAF adapter and sandbox, and migrate one pilot agent.
- Gates: worktree/status preflight; uv sync; Ruff; Pyright; pytest; changed-code coverage; full CI.
- Blockers: no local filesystem/worktree access in this session; do not remove Chavess without equivalence evidence; do not enable host shell or silent cloud fallback.


## Repository governance and cleanup — 2026-12-18

- PR #26 merged to `main` (merge commit `021f5e4539a03cf410ba24cea3f3ee672b0e10af`).
- GitHub reports repository default branch `codex/backend-cli-mcp-ci-memory`; `main` remains NAF's canonical development branch. The setting has not been changed in-chat.
- GitHub's built-in `delete_branch_on_merge` setting is currently false; automatic deletion was not enabled despite the expected UI setting.
- Issue #27 / PR #28 adds a separate conservative branch-cleanup Action. It only deletes exact merged PR refs or unreferenced refs with zero commits ahead of `main`; it preserves default/canonical/protected refs and any open PR/issue references, and rechecks SHA before deletion.
- PR #28 CI run `50419399691` passed all jobs (274 tests, 85.82% coverage, REST↔MCP, isolated Docker Compose, API smoke, Postgres RLS). Actual deletion still waits for PR merge and its resulting main push.
- Existing Project automation failed in run `50417390292`: `actions/add-to-project@v2` could not resolve org ProjectV2 #1. The YAML exists only on the stale default branch; token/project access still needs correction.
- Desktop repository/branch control remains a specified but incomplete product capability; current Git service only exposes repository root/status/init, while branch/worktree and GitHub Issues/PR write operations remain unimplemented.
- The four pre-existing open issues are #15 Gallery mapping, #16 validated SDLC intake preview/commit boundary, #19 NAF runtime boundary, and #20 Deep Agents harness adoption. They are not cleanup defects and remain open for their documented scopes.
