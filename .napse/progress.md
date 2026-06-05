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

## Decisões aplicadas (origem: Notion + Linear)

- **Stack de dados (NAPSE-7 atualizada 2026-06-04)**: Postgres + Redis + Qdrant + Neo4j entram desde o início, cada um com função distinta. Supera a versão "pgvector-only".
- **Auth (NAPSE-8)**: Auth própria + RLS no Postgres (GoTrue/Supabase descartados).
- **Observabilidade IA (NAPSE-8)**: Langfuse, descartando LangSmith.
- **Runtime (NAPSE-20)**: camada separada. MVP = embedded simples; formalização pós-MVP.
- **Coordenação multiagente (NAPSE-6/20)**: regra de ouro — **NOF especifica · AgentCortex decide · Runtime executa.**
- **GovernanceCortex (NAPSE-5)**: nome único do plano de governança transversal. `ClinicCortex` deixa de existir como nome de plano transversal.
- **Tools e conectores**: o NAF SDK implementa contratos e mecânica genérica via MCP; WhatsApp/Evolution e outros canais são adapters posteriores.
- **Control planes**: CLI (NAPSE-35) e frontend (NAPSE-34) consomem os mesmos contratos canônicos; não carregam orquestração paralela.
- **Continuidade**: toda sessão termina com cache checkpoint obrigatório em `.napse/`.
- **Harness upstream**: Chavess fornece engine/control plane; Napse Core adapta e expõe exclusivamente `.napse/` via `naf-mcp:interna`.
- **Evals por agente**: ativação e release exigem manifesto, casos, baseline e resultado PASS próprios.

## Pendências para `/state-sync`

- Revisar e remover ocorrências históricas de `ClinicCortex` na página Notion "Arquitetura da Empresa"; a decisão arquitetural atual já foi adicionada.
- Página NOF está vazia — precisa ser preenchida antes da Missão F8 (Agente de Gestão do Conhecimento).
- Implementar o adapter Chavess → Napse Core em NAPSE-30.
