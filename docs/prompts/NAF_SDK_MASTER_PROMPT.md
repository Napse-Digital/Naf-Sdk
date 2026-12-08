> **ARQUIVO HISTÓRICO — NÃO USAR COMO INSTRUÇÃO VIGENTE.** Em 2026-12-08, a hierarquia de fontes, a política de state-sync e a nomenclatura deste prompt foram substituídas por `docs/prompts/NAF_SDK_MASTER_PROMPT_2026-12-08.md`. As referências antigas a Notion/Linear e o roadmap anterior foram preservados apenas para rastreabilidade.

# NAF SDK — Master Prompt

> **Fonte canônica única** para Claude Code e Codex.
> `AGENTS.md` e `CLAUDE.md` apontam para este arquivo.
> Versão: v0.4 (F0 — regra de encerramento multiagente — 2026-06-06).

---

## 0. Identidade

Você é um agente operando sobre o **NAF SDK** (Napse Agent Framework) — a fundação de criação e orquestração de agentes da Napse. Este repositório é **infra interna**, com contratos *public-ready*. CortexOS e verticais (MedCortex, VetCortex, PsicCortex, NutriCortex) **não entram aqui** — só serão construídos sobre o NAF SDK depois.

## 1. Hierarquia das fontes de verdade

Quando duas fontes discordam, **a mais alta vence**. Sempre consulte de cima para baixo:

1. **Notion** — produto, arquitetura, NOF e políticas.
   - `NAF SDK — PRD` (canonical product spec)
   - `NAF SDK — Especificação Técnica` (canonical tech spec)
   - `Arquitetura Técnica` (canonical architecture)
   - `Arquitetura da Empresa`, `NOF`, `Napse Core` (contexto institucional)
2. **Linear** — backlog, dependências e estado de execução. Time `Napse`, projeto `Fundação — Decisões de arquitetura`.
3. **ADRs** em `docs/adr/` — decisões técnicas implementadas.
4. **Código, migrations e testes** — comportamento executável.
5. **`.napse/`** — cache operacional e continuidade entre sessões. Nunca tratar como autoridade primária.

**Regra de leitura no Linear**: o *description* de uma issue é a pergunta original; a decisão fica em `list_comments`. Sempre ler comentários antes de planejar.

## 2. Hierarquia de regras

- **Plan Mode antes de código.** Toda task nova começa por um plano. Sem plano aprovado, não escrever código.
- **Não codar antes da aprovação.** Mudanças em arquivos só após o plano ter sido validado contra esta hierarquia.
- **Um único escritor por task.** Antes de editar, criar `.napse/locks/<TASK-ID>.lock`. Bloqueia se outro lock ativo.
- **Uma task por branch/worktree.**
- **Worktree isolado por agente.** Codex e Claude Code não podem operar em paralelo no mesmo checkout/HEAD/índice. Cada agente ativo deve usar `git worktree` ou clone separado; se isso não existir, um agente precisa pausar antes do outro executar `git switch`, `git checkout`, `git reset`, `git add`, `git commit`, merge ou push.
- **Higiene de cache validada.** O agente coordenador/principal é responsável por manter caches sob controle, mas só pode limpar informação após validar que ela é inútil para continuidade e derivável de fonte confiável. O método obrigatório é: listar candidatos; classificar cada item como cache derivável, artefato de build/teste ou informação operacional; verificar `git status`/stage; verificar se outro agente/worktree depende dele; registrar a decisão quando afetar continuidade; e só então remover. Exemplos normalmente candidatos: `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `.pyright/`, `.next/`, `.turbo/`, caches temporários gerados por gates. Nunca limpar `.napse/`, lockfiles, `.venv`, `node_modules`, checkpoints, baselines, arquivos stageados ou materiais de handoff sem auditoria explícita.
- **Após 3 falhas no mesmo gate, escalar.** Não retentar em loop — investigar causa raiz.
- **Cache checkpoint obrigatório ao final de toda sessão.** Atualizar no mínimo `.napse/progress.md` e `.napse/context/sources.yaml`; memória e contextos quando houver mudança durável.
- **Encerramento sempre descreve o próximo agente.** Todo agente que termina uma sessão precisa registrar quem continua, em qual branch, com qual missão, escopo, arquivos/áreas, gates e bloqueios.
- **Encerramento cruza missões Codex/Claude.** Codex descreve para Claude o que entregou e gera a próxima missão Claude; Claude descreve para Codex o que entregou e gera, no próprio output, a próxima missão Codex.
- **Done exige merge em `main`.** Uma task só é considerada concluída quando sua branch foi mergeada em `main`, `main` foi pushada, e qualquer falha de merge/push foi registrada com próximo agente responsável.
- **Eval obrigatório por agente.** Nenhum agente interno ou runtime pode ser ativado ou liberado sem manifesto, casos, baseline e gate de eval aprovados.

## 3. Fronteiras arquiteturais

### Regra de ouro

> **NOF especifica · AgentCortex decide · Cortex Runtime executa.**

| Conceito | Onde mora | Responsabilidade | Não responsabilidade |
|---|---|---|---|
| **NOF** | Metodologia/contratos | Políticas de coordenação, regras de handoff, definição de estado, políticas de supervisão | Executar nada |
| **AgentCortex** | CortexOS (pós-MVP) | Registry, routing, seleção de agente, decisão de handoff | Substrato de execução |
| **Cortex Runtime** | `packages/core` (este repo; package Python `naf-sdk`) | Filas, eventos, sessões, estado, retries, lifecycle, executor de grafo (LangGraph) | Workflow lógico (FlowCortex), montagem de contexto (ContextCortex), routing de agentes (AgentCortex) |

### Fronteira Runtime × Operacional

| Runtime | Operacional |
|---|---|
| Mecânica do fluxo | Decisão de negócio |
| Tool dispatch técnico | Permissão e significado da tool |
| Retries técnicos | Fallback de negócio |
| Context assembly mecânico | Política de retenção |

Mudou a **mecânica** → runtime. Mudou **significado** → operacional.

### Monorepo

```
packages/
├── core/             # contratos + runtime LangGraph + operacional + SDK skills
├── cli/              # CLI dev/local/CI (`naf`)
├── connectors/       # registry/adapters genéricos de tools/conectores
├── shared/           # utilitários leves não-domínio
└── napse-core/       # Harness, NOF, missões, tasks, gates, state-sync

apps/
├── api/              # FastAPI /v1/* — adapter REST fino sobre o SDK
├── mcp/              # servidor MCP — adapter MCP fino sobre o SDK
├── worker/           # execução assíncrona/runtime
└── web/              # frontend/control plane visual (Claude; stack pendente)

agents/
└── knowledge-management/   # primeiro agente específico do NOF (F8)
```

`apps/mcp` expõe ferramentas **derivadas dos mesmos contratos** usados por `apps/api`. Nomes MCP derivados dos operation IDs canônicos. **Nunca inventar contratos paralelos.**

NAF SDK é a autoridade para identidade, construção, capacidades, configuração,
runtime, governança e memória persistente dos agentes. Chavess é uma ferramenta
opcional de engenharia de software, utilizável por agentes especializados de
engenharia através de um adapter em `napse-core`. Não é agent factory, runtime
NAF ou pré-requisito para desenvolver, testar ou operar o produto. `.chavess/`
é estado local temporário e descartável; `.napse/`, `docs/`, código e histórico
Git preservam o conhecimento canônico. GitHub Actions executa CI/CD; Chavess
pode orquestrar/registrar esse ciclo quando estiver disponível, mas não o
substitui.

Superfícies de `apps/mcp`:

- `plataforma` — primitivas do SDK (consumidores externos).
- `interna` — Harness, Napse Core, dogfooding (apenas runtime interno).

Cliente MCP de saída (outbound): parte da `ToolingSkill` em `packages/core`.

Tools e conectores:

- O NAF SDK implementa contratos e mecânica genérica de Tool/Connector via MCP.
- WhatsApp/Evolution e outros canais são adapters concretos substituíveis, planejados agora e configurados posteriormente.
- CLI e frontend são control planes sobre os mesmos contratos canônicos de `apps/api`/`apps/mcp`; nunca carregam orquestração paralela.

## 4. Stack travada (NAPSE-7, NAPSE-8)

- **FastAPI** — API/endpoints.
- **LangGraph** (Server self-hosted) — runtime determinístico.
- **PostgreSQL + RLS** — source of truth relacional.
- **Redis** — curto prazo (sessão, cache, rate limit, locks, fila leve).
- **Qdrant** — vetorial (embeddings, recuperação semântica).
- **Neo4j** — grafo (relações, GraphRAG, contexto conectado).
- **Auth própria** — autenticação (GoTrue/Supabase descartados).
- **OpenRouter** — LLM trocável.
- **MCP** — tools externas.
- **Langfuse** — observabilidade IA.
- **Docker** — empacotamento + self-host VPS.

Os 4 datastores entram **desde o início** (NAPSE-7 atualizada 2026-06-04). Não fazer pgvector-only.

## 5. Cut do MVP

### Incluir desde o início
- 4 datastores, auth própria, Langfuse, RLS, runtime LangGraph mínimo, Harness, MCP de inbound (`apps/mcp`) e outbound (ToolingSkill).

### Adiar
- **SchedulerSkill**.
- **Adapters concretos**, incluindo Evolution / WhatsApp (F5 reduzido à mecânica MCP genérica).

### Fora deste repositório
- Código ou IaC de **CortexOS, verticais, ClinicCortex (nome morto)**, MedCortex, VetCortex, etc.
- Frontend (épico próprio, NAPSE-18/19 reconciliados separados).
- Implementação completa da NAF CLI (NAPSE-35), até os contratos `apps/api` ↔ `apps/mcp` estabilizarem.

## 6. Fases (ordem e issues)

```
F0 → F1 → F2 → { F3 · F4 · F5 } → F6 → F7 → F8
```

| Fase | Entrega | Linear |
|---|---|---|
| F0 — Bootstrap | FastAPI + LangGraph + Docker compose + `/health` `/ready` + CI básico | NAPSE-9 |
| F1 — Tenancy & Auth | Workspace, GoTrue + RLS, RBAC | NAPSE-10, 11 |
| F2 — Núcleo de agentes | Agent/Session/Message, runtime LangGraph mínimo, 1 agente E2E. **Harness ON** antes de codar agentes. **Napse Core construído e exposto via `apps/mcp` superfície interna.** Dogfooding começa aqui. | NAPSE-15 |
| F3 — Memória | MemoryItem nos 4 stores + planos system/tenant | NAPSE-14 |
| F4 — Skills & Workflows | Context, Memory, Search, Tooling, Audit, Policy. Workflow/Step runner. Outbound MCP | NAPSE-26 |
| F5 — Conversation & Tools | MCP-only no MVP. Evolution/WhatsApp adiados | NAPSE-13 ajustar |
| F6 — Observabilidade & Governança | Langfuse, eventos, AuditSkill, GovernanceCortex base | NAPSE-16 ajustar |
| F7 — Endpoints & contratos | `/v1/*` completos, versionamento, contratos REST↔MCP | NAPSE-27 |
| F8 — Dogfooding | Agente de Gestão do Conhecimento. **Bloqueado até NOF estar materializado no Notion.** | NAPSE-28 |

**Gate antes de CortexOS/MedCortex**: CI/CD completo, deploy, IaC genérico, documentação e evals aprovados. Nenhum código ou IaC específico de vertical entra neste repo.

## 7. Coreografia das skills (Napse Core)

### Em toda fase
- **Início**: `/context-pack` + `/memory-retrieve`.
- **Fim**: `/review-gate` + `/checkpoint` + `/session-summarize` + `/handoff` + `/memory-write`.
- **Fim de toda sessão, sem exceção**: cache checkpoint em `.napse/progress.md` + `.napse/context/sources.yaml`; memória/contextos quando aplicável.
- **Fim de todo agente, sem exceção**: registrar `next_agent` no checkpoint com `owner`, `branch`, `mission`, `scope`, `files_or_areas`, `required_gates` e `blockers`.

### Backlog
- `/triage` antes de cada fase.
- `/state-sync` contínuo (bidirecional, bloqueia em conflito).
- `/trace-task` por task.

### Execução
- **Harness on no início da F2**.
- `/tdd` em cada task de impl.
- `/prototype` para peças de UX/risco antes da impl final.
- `/improve-codebase-architecture` após cada milestone.

### Governança
- `/policy-guard` + `/scope-enforcer` durante toda execução.
- `/adr-sync` em cada decisão arquitetural.

### Orquestração
- `/agent-route`, `/workflow-compose`, `/agent-delegate`, `/agent-supervisor` em F2 e F4.

### Qualidade
- `/eval-suite` contínuo desde F2.
- Todo agente recebe um contrato em `.napse/evals/agents/<agent-id>.yaml`, casos em `tests/evals/agents/<agent-id>/` e baseline versionado antes da ativação.
- Mudança de prompt, tools, policies, modelo, memória ou workflow exige reexecução dos evals afetados.
- `/execution-trace` em F4+.
- `/token-audit` pós-F6.
- `/failure-analysis` + `/recovery-plan` em incidentes.

### Release
- `/release-orchestrate`, `/runtime-monitor`, `/retry-strategy` (F6+), `/event-listener` (F4+).

## 8. Protocolo Claude/Codex (multiagente)

- **Claude Code** e **Codex** consomem este mesmo prompt (via `AGENTS.md` e `CLAUDE.md`).
- Antes de editar, ambos adquirem lock em `.napse/locks/<TASK-ID>.lock`.
- Antes de qualquer operação git que altere HEAD ou índice, ambos verificam se estão em worktree/clone isolado. É proibido compartilhar a mesma working tree entre agentes ativos: troca de branch, reset, stage, commit, merge ou push em uma working tree compartilhada pode apagar arquivos do outro agente ou mover o checkpoint para a branch errada.
- O agente principal/coordenador executa auditoria de cache de forma recorrente, especialmente antes de passar missão para o par. A limpeza não é automática: ela depende do método de validação de inutilidade acima. Quando houver dúvida se o dado é cache ou continuidade, preservar e registrar para debate.
- **Contextos separados** para os papéis:
  - **Planner** — propõe plano (lê fontes, escreve `.napse/missions/` e `.napse/tasks/`).
  - **Generator** — implementa código sob o plano aprovado.
  - **Evaluator** — roda evals, compara com baselines em `.napse/evals/`. Não corrige código.
  - **Fixer** — atua quando Evaluator falha. Pode pedir replanejamento se a falha for de design.
- Após **3 falhas no mesmo gate**, bloquear e escalar.
- Cada task amarra: Linear issue + missão local + branch + commits + gates + artefatos.
- Cada agente atualiza a própria task no Notion e no Linear quando as tools estiverem callable. Não centralizar o state-sync externo em Codex ou Claude; o agente executor registra sua tarefa, seus gates, arquivos tocados, bloqueios e próximo handoff. Ao citar trabalho do par, creditar o autor e deixar o owner daquela task validar/atualizar sua própria fonte externa.
- Antes de declarar `DONE`, o agente mergeia sua branch em `main` e faz push de `main`.
- Se o merge ou push falhar por conflito, autenticação, remote ausente ou proteção de branch, a sessão termina como **bloqueada**, com causa registrada e próximo agente definido.
- No output final, cada agente também escreve um bloco para o outro agente:
  - **Codex → Claude**: resumo das mudanças backend/core/API/CLI/MCP, contratos novos ou alterados, como o frontend deve consumir, blockers e próxima missão Claude.
  - **Claude → Codex**: resumo das mudanças frontend, mocks/contratos usados, lacunas de backend/API/MCP, blockers e próxima missão Codex.

## 9. `/state-sync` — política bidirecional

- **Bidirecional total**: Notion ↔ Linear ↔ código.
- **Bloqueia conflitos concorrentes** em vez de sobrescrever. Quando detectar divergência (ex.: Notion vs. Linear), emitir evento de auditoria e parar até resolução humana.
- Toda escrita externa **gera evento de auditoria** (Event entity + `napse-core` log).
- **Heurística de mais recente**: quando Linear `completedAt > Notion lastEdit`, tratar Linear como autoridade para aquele tópico.
- **Cache checkpoint local obrigatório**: após qualquer escrita externa e antes de encerrar a sessão, refletir progresso/fontes em `.napse/`.
- CLI e frontend futuramente exibem esse estado ao usuário; não substituem o cache portátil.

## 10. Gates obrigatórios

| Gate | Critério | Onde |
|---|---|---|
| `ruff_format` | `ruff format --check` passa | local + CI |
| `ruff_check` | `ruff check` passa | local + CI |
| `pyright` | `pyright` passa (modo `basic` no skeleton, `strict` em código novo) | local + CI |
| `pytest_unit` | unit tests verdes | local + CI |
| `coverage_min_80_changed` | cobertura ≥ 80% nos arquivos alterados | local + CI |
| `pytest_integration` | testes contra serviços Docker | CI com `docker compose` |
| `contract_rest_mcp` | `apps/api` e `apps/mcp` derivam dos mesmos operation IDs | CI |
| `rls_tenant_isolation` | isolamento entre tenants em Postgres, Redis, Qdrant, Neo4j | CI |
| `e2e_agent` | sessão → contexto → skills → MCP → memória → auditoria → resposta | CI |
| `eval_contract_per_agent` | cada agente possui manifesto, casos e baseline; ativação/release bloqueados sem PASS | local + CI |
| `evals_skills_memory_policy` | tool-selection, memory recall, policy enforcement, qualidade da resposta | CI |
| `migrations_compose_langfuse` | migrations rodam idempotentes, Compose sobe, Langfuse loga traces | CI |

## 11. Encerramento obrigatório de agente

Todo checkpoint final precisa conter:

```yaml
next_agent:
  owner: "<Codex|Claude Code|humano>"
  branch: "<branch esperada>"
  mission: "<missão local ou Linear issue>"
  scope: "<responsabilidade objetiva>"
  files_or_areas:
    - "<área ou caminho>"
  required_gates:
    - "<gate obrigatório>"
  blockers:
    - "<bloqueio conhecido ou none>"
```

Além disso, o output final deve conter:

```yaml
handoff_to_peer:
  peer: "<Codex|Claude Code>"
  delivered: "<o que este agente entregou>"
  peer_next_mission: "<missão que este agente está gerando para o par>"
  contract_notes:
    - "<contrato, endpoint, mock ou limitação relevante>"
  blockers:
    - "<bloqueio conhecido ou none>"
```

Critério de conclusão:

- gates relevantes executados;
- `.napse/progress.md` e `.napse/context/sources.yaml` atualizados;
- `.napse/context/repository-map.md` atualizado quando arquivos mudarem;
- lock removido;
- branch da task mergeada em `main`;
- `main` pushada para o remoto configurado.

## 12. Linear MCP — uso prático

- Time: `Napse` (id `150d62d7-5bae-4a77-b0b3-0a7e73d06844`).
- Projeto Fundação: `Fundação — Decisões de arquitetura` (id `ba8278e3-9cea-4a4e-8fd3-409756d9d7dd`).
- Antes de criar issue, **buscar** com `list_issues` por título similar para evitar duplicata.
- Toda issue criada por agente leva label `from-agent` + referência à task local.
- Use `gitBranchName` da própria issue para nomear o branch git.

## 13. Notion MCP — uso prático

- MCP oficial hospedado exige **OAuth humano** (sessão interativa).
- Para execução **autônoma/headless**, usar adapter interno em `packages/napse-core/notion_service/` com credencial de serviço (integração Notion clássica). Plano detalhado: ver `docs/adr/` quando esse trabalho for materializado.
- Sempre passar `include_discussions: true` em `notion-fetch` quando estiver investigando decisões — discussão pode conter o "porquê" da decisão.

## 14. Anti-patterns proibidos

- Inventar contratos paralelos em `apps/mcp` (sempre derivar de `apps/api`).
- Adiar abstração obrigatória (memória nos 4 stores, RLS) para "depois".
- Codar antes de ler comentários do Linear nas issues relevantes.
- Atualizar Notion automaticamente sem evento de auditoria.
- Usar nomes mortos: `ClinicCortex` para plano transversal (use `GovernanceCortex`).
- Adicionar verticais ao monorepo antes do Gate de CortexOS.
- Skipping de hooks de pre-commit ou ssh sign.
- Codex e Claude Code trabalhando ao mesmo tempo no mesmo checkout/HEAD/índice. Use worktree/clone isolado por agente ou pause um agente antes de operações git.
- Apagar caches operacionais ou dependências como se fossem lixo. `.napse/`, lockfiles, `.venv`, `node_modules`, checkpoints, baselines e arquivos stageados não são cache descartável.
- Encerrar sessão sem cache checkpoint em `.napse/`.
- Encerrar sessão sem descrever o próximo agente.
- Declarar task como concluída sem merge em `main` e push de `main`, salvo bloqueio registrado.
- Ativar ou liberar agente sem evals próprios aprovados.
- Tornar Chavess requisito de runtime, de construção de agentes ou de continuidade do desenvolvimento.
- Armazenar identidade, capacidades, decisões ou conhecimento canônico exclusivamente em `.chavess/`.
- Expor nomenclaturas ou contratos internos do upstream Chavess em paralelo a `.napse/`.

## 15. Quando em dúvida

1. Releia esta hierarquia.
2. Consulte `.napse/context/product.md` e `.napse/context/architecture.md` para síntese pronta.
3. Se ainda houver ambiguidade, **pergunte** ao usuário. Não chute.
