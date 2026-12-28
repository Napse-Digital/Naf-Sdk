# Contexto de Arquitetura — NAF SDK (cache histórico)

> LEGADO: síntese derivada da arquitetura antiga de NAF SDK. Não é arquitetura vigente da Napse nem baseline para o NAF atual.

> Síntese destilada das fontes Notion + decisões Linear NAPSE-5–8/NAPSE-20. Atualizar via `/state-sync`.

## 1. Posição na arquitetura da Napse

```
NAF SDK  (fundação — criação e orquestração de agentes)
   ├── Agentes internos da Napse    (dogfooding; F8)
   ├── Napse Agents                 (autônomos — produto + interno)
   └── CortexOS  (núcleo do IAaaS)   (pós-MVP)
          └── Verticais: MedCortex · VetCortex · PsicCortex · NutriCortex
```

Este repositório constrói **o núcleo do NAF SDK**. CortexOS, Vertical Packs e Cortex Engines ficam fora.

## 2. Camadas

| Camada | Conteúdo | Tecnologia |
|---|---|---|
| Application | Endpoints `/v1/*`, auth, contratos | **FastAPI** (`apps/api`) |
| Adapter MCP | Superfícies plataforma + interna | **MCP server** (`apps/mcp`) |
| Operational | Skills de negócio, policies, workflows, validação, auditoria | Python — `packages/core` (package `naf-sdk`, sobre runtime) |
| Runtime | Graph executor, router, planner, tool dispatch — determinístico | **LangGraph** (Server self-hosted) |
| Agent orchestration | Registry, routing, workflows, agent lifecycle, policies and evals | `packages/core` + `packages/napse-core` |
| Coding toolkit integration | Software project/task execution, repository operations and quality gates | Chavess adapter (optional capability for coding agents) |
| Memory & Context | Curto prazo, relacional, semântico, grafo | Redis · Postgres · Qdrant · Neo4j |
| Integration | Modelos e ferramentas externas; adapters substituíveis | OpenRouter (LLM) · MCP (tools) |

## 3. Regra de ouro (NAPSE-6 / NAPSE-20)

> **NOF especifica · AgentCortex decide · Cortex Runtime executa.**

- **NOF** (metodologia, não software) — políticas de coordenação, regras de handoff, definição de estado.
- **AgentCortex** (no escopo CortexOS, pós-MVP) — registry, routing, seleção, decisão de handoff.
- **Cortex Runtime** (no NAF SDK) — filas, eventos, sessões, estado, retries, lifecycle, executor de grafo.
  - **OWNS**: substrato de execução.
  - **NÃO OWNS**: lógica de workflow (FlowCortex), montagem de contexto (ContextCortex), routing de agentes (AgentCortex). Esses **rodam sobre** o runtime.

## 4. Runtime × Operacional (NAF SDK interno)

| Runtime (mecanismo) | Operacional (negócio) |
|---|---|
| Fluxo/grafo de execução | Qual skill, qual ordem, significado |
| Tool dispatch (chamada técnica) | Permissão e significado da ferramenta |
| Retries/failover técnicos | Fallback de negócio, políticas |
| Context assembly (mecânica) | O que entra no contexto (política), retenção |

Regra: muda a **mecânica do fluxo** → runtime; é **significado/decisão de negócio** → operacional.

## 5. Stack oficial

| Componente | Função |
|---|---|
| FastAPI | Servidor de API (endpoints, auth) |
| LangGraph | Runtime (Server self-hosted; Cloud opcional) |
| PostgreSQL | Relacional/transacional, source of truth, RLS |
| Redis | Curto prazo: sessão, cache, rate limit, locks, fila leve |
| Qdrant | Vetorial: embeddings, recuperação semântica |
| Neo4j | Grafo: relações, GraphRAG, contexto conectado |
| OpenRouter | LLM provider trocável |
| MCP | Tools externas (inbound: `apps/mcp`; outbound: ToolingSkill) |
| Docker | Empacotamento, self-host na VPS |
| Langfuse | Observabilidade de IA |
| Auth própria | Autenticação (GoTrue/Supabase descartados) |

## 6. Entidades núcleo

| Entidade | Persistência | Relacionamentos |
|---|---|---|
| Workspace | Postgres | 1:N Agents/Skills/Workflows |
| Agent | Postgres | N:1 Workspace; 1:N Sessions |
| Session | Postgres + Redis | N:1 Agent; 1:N Messages |
| Message | Postgres | N:1 Session |
| Workflow | Postgres | 1:N Steps |
| Step | Postgres | N:1 Workflow; N:1 Skill |
| Skill | Postgres | N:N Agents/Workflows |
| MemoryItem | Postgres + Redis + Qdrant + Neo4j | N:1 Agent/Session |
| ToolCall | Postgres | N:1 Step/Session |
| Event | Postgres + observability | N:1 Agent/Workflow/Session |

Estados: Session (aberta / ativa / encerrada); Workflow run (pendente / executando / concluído / falho).

## 7. SDK Skills

`MemorySkill` · `ContextSkill` · `SearchSkill` · `ToolingSkill` · `AuditSkill` · `PolicySkill` · `SchedulerSkill` (adiado).

> SDK skills são unidades de negócio runtime do NAF SDK. Não confundir com **Napse Core skills** (metodologia build-time como `/grill-me`) nem com **Cortex engines** (capacidades product-facing do CortexOS).

## 8. Memória — dois planos

| Plano | Conteúdo | Escopo |
|---|---|---|
| System Memory | Templates de workflow, padrões anonimizados, inteligência do sistema | Compartilhado entre tenants |
| Tenant Memory | PII/PHI, histórico, conversas | Estritamente isolado por tenant |

Cruzamento entre tenants só ocorre via System Memory, com dado anonimizado.

## 9. Monorepo (este repositório)

```
packages/
├── core/             # contratos, runtime LangGraph, memória, operacional e SDK skills
├── cli/              # CLI dev/local/CI (`naf`)
├── connectors/       # registry/adapters genéricos de Tool/Connector
├── shared/           # utilitários leves sem regra central
└── napse-core/       # Harness, NOF, missões, tasks, gates e state-sync

apps/
├── api/              # FastAPI /v1/*
├── mcp/              # servidor MCP da Napse (superfícies plataforma + interna)
├── worker/           # execução assíncrona/runtime
└── web/              # frontend/control plane visual (Claude; stack pendente)

agents/
└── knowledge-management/    # primeiro agente específico do NOF (F8)

tests/{unit, integration, contract, e2e, evals}
infra/{compose, docker, migrations, ci}
docs/{adr, architecture, prompts, runbooks}
```

Nomes MCP derivados dos operation IDs canônicos de `apps/api`. Sem contratos paralelos.

## 10. Superfícies MCP de `apps/mcp`

| Superfície | Escopo | Consumidores |
|---|---|---|
| `plataforma` | Primitivas do SDK | Agentes externos via MCP |
| `interna` | Harness, Napse Core, dogfooding | Apenas runtime interno |

## 11. Pendências de nomenclatura

- **Camada de Fabrication** (builder low-code): nome a definir. Candidatos: `Napse Fabric`, `CortexForge`. `Cortex Studio` colide com `Napse Studio`. Não entra no MVP do SDK.
- **`ClinicCortex`** está morto como nome de plano transversal (NAPSE-5). Substituído por `GovernanceCortex`. A decisão atual foi adicionada ao Notion; ocorrências históricas ainda precisam ser revisadas.

## 12. Tools e control planes

- O SDK possui contratos e mecanismos genéricos de Tool/Connector: registry, discovery, configuração tenant-aware, capabilities, health, dispatch, policies, lifecycle e auditoria.
- `apps/mcp` expõe as primitivas canônicas; `ToolingSkill` executa outbound MCP.
- WhatsApp/Evolution e outros canais são adapters concretos substituíveis, fora do núcleo atual.
- CLI (NAPSE-35) e frontend (NAPSE-34) são control planes sobre `apps/api`/`apps/mcp`, sem lógica paralela de orquestração.
- O frontend aguarda imagens de referência; a CLI terá identidade `NAPSE` desenhada com `@`.

## 13. Cache checkpoint

O Napse Core deve executar um cache checkpoint ao final de toda sessão. Esse
checkpoint registra progresso e fontes em `.napse/`, preservando continuidade
portátil mesmo antes de CLI/frontend oferecerem acompanhamento visual.

O checkpoint final também registra `next_agent` com owner, branch, missão,
escopo, arquivos/áreas, gates e bloqueios. O estado `DONE` de uma task exige
branch mergeada em `main` e `main` pushada; conflito, remote ausente, autenticação
ou proteção de branch encerram a sessão como bloqueada, não concluída.

## 14. Chavess como toolkit especializada de coding

- O **NAF SDK** é o framework geral de criação, composição, execução e avaliação
de agentes. Ele atende agentes de qualquer domínio, não apenas coding agents.
- **Chavess** é uma toolkit especializada de engenharia de software, consumida
pelo coding agent como ferramentas/capacidades através de um adapter do NAF.
- Chavess não é o runtime geral do NAF, não substitui seu lifecycle de agentes e
não deve ser requisito para agentes de pesquisa, mídia ou operações.
- O adapter deve traduzir operações Chavess para contratos de tool do NAF,
expondo apenas capacidades explicitamente autorizadas e resultados estruturados.
- O Napse Digital Desktop permanece o control plane visual do usuário; NAF API,
MCP e CLI são superfícies de integração/automação, não control planes concorrentes.
- Cada domínio mantém seu próprio runtime ou toolkit especializado quando
necessário; o NAF coordena essas capacidades sem absorver suas responsabilidades.

## 15. Evals por agente

Todo agente interno ou runtime possui contrato de eval próprio antes de ser
ativado. O contrato inclui manifesto, casos, baseline, thresholds e evidência do
último resultado. Alterações de prompt, tools, policies, modelo, memória ou
workflow invalidam o resultado anterior e exigem nova avaliação.

## 16. Dynamic workflows em LangGraph

O primeiro corte dos padrões de dynamic workflow foi implementado em
`packages/core/src/naf_sdk/runtime/patterns.py` com LangGraph puro:

- `classify_and_act`
- `fanout_and_synthesize`
- `adversarial_verification`
- `generate_and_filter`
- `tournament`
- `loop_until_done`

Esses builders são determinísticos e recebem funções injetáveis; LLM/OpenRouter
entra em slice posterior como provider plugável sobre os mesmos contratos.
Deep Agents não é dependência do runtime. O comportamento é inspirado nos
padrões de workflows dinâmicos, mas a implementação pertence ao NAF SDK.

Os contratos públicos iniciais ficam em `naf_sdk.contracts` e devem ser
consumidos por `apps/api`, `apps/mcp`, CLI e frontend sem shapes paralelos.

## 17. F0 multiagente e memória

Em 2026-06-05, a execução foi separada em duas missões:

- **Codex**: backend/API, CLI, MCP, CI/CD, contratos, serviços core e divisão de memória.
- **Claude Code**: somente frontend/control plane visual, consumindo contratos/API/MCP.

O layout físico foi migrado para `packages/{core,cli,connectors,shared,napse-core}` e
`apps/{api,mcp,worker,web}`. Os nomes de distribuição Python internos permanecem
compatíveis no primeiro corte (`naf-sdk`, `naf-api`, `naf-mcp`, `naf-worker`).

A divisão de memória agora possui interfaces no core antes de adapters reais:

- Postgres: source of truth de `MemoryItem`, agents, sessions, workflows e events.
- Redis: sessão curta, cache, locks, rate limit e fila leve.
- Qdrant: busca semântica e embeddings.
- Neo4j: relações, GraphRAG e contexto conectado.

Langfuse permanece como observabilidade oficial. LangSmith foi planejado como
provider adicional para LangGraph, mas sua ativação concreta depende de
state-sync formal em Notion/Linear; o código atual inclui apenas `TraceProvider`
vendor-neutral.
