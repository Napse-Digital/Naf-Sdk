# Contexto de Arquitetura — NAF SDK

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
| Application | Endpoints `/v1/*`, auth, contratos | **FastAPI** (`apps/naf-api`) |
| Adapter MCP | Superfícies plataforma + interna | **MCP server** (`apps/naf-mcp`) |
| Operational | Skills de negócio, policies, workflows, validação, auditoria | Python — `packages/naf-sdk` (sobre runtime) |
| Runtime | Graph executor, router, planner, tool dispatch — determinístico | **LangGraph** (Server self-hosted) |
| Harness/Napse Core | Missões, tasks, gates, state-sync, evals | `packages/napse-core` |
| Memory & Context | Curto prazo, relacional, semântico, grafo | Redis · Postgres · Qdrant · Neo4j |
| Integration | Modelos e ferramentas externas | OpenRouter (LLM) · MCP (tools) |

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
| MCP | Tools externas (inbound: `apps/naf-mcp`; outbound: ToolingSkill) |
| Docker | Empacotamento, self-host na VPS |
| Langfuse | Observabilidade de IA |
| GoTrue | Auth self-hosted |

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
├── naf-sdk/          # contratos, runtime LangGraph, operacional e SDK skills
└── napse-core/       # Harness, NOF, missões, tasks, gates e state-sync

apps/
├── naf-api/          # FastAPI /v1/*
├── naf-mcp/          # servidor MCP da Napse (superfícies plataforma + interna)
└── naf-worker/       # execução assíncrona/runtime

agents/
└── knowledge-management/    # primeiro agente específico do NOF (F8)

tests/{unit, integration, contract, e2e, evals}
infra/{compose, docker, migrations, ci}
docs/{adr, architecture, prompts, runbooks}
```

Nomes MCP derivados dos operation IDs canônicos do `naf-api`. Sem contratos paralelos.

## 10. Superfícies MCP do `naf-mcp`

| Superfície | Escopo | Consumidores |
|---|---|---|
| `plataforma` | Primitivas do SDK | Agentes externos via MCP |
| `interna` | Harness, Napse Core, dogfooding | Apenas runtime interno |

## 11. Pendências de nomenclatura

- **Camada de Fabrication** (builder low-code): nome a definir. Candidatos: `Napse Fabric`, `CortexForge`. `Cortex Studio` colide com `Napse Studio`. Não entra no MVP do SDK.
- **`ClinicCortex`** está morto como nome de plano transversal (NAPSE-5). Substituído por `GovernanceCortex`. Página Notion "Arquitetura da Empresa" ainda precisa ser atualizada via `/state-sync`.
