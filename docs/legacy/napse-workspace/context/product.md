# Contexto de Produto — NAF SDK (cache histórico)

> LEGADO: síntese derivada da arquitetura antiga de NAF SDK. Não é Product Specification atual nem substitui decisões em Napse, NAF atual ou ALDC.

> Síntese destilada das fontes de verdade (Notion + Linear). Atualizar via `/state-sync`.

## 1. O que é

**NAF SDK** (Napse Agent Framework) é o framework fundacional de criação e orquestração de agentes da Napse. **Infra interna agora**, com contratos *public-ready* para virar produto (Cortex) depois.

Tudo que tem IA na Napse roda sobre o NAF SDK:

- Agentes internos da empresa (dogfooding).
- Napse Agents (autônomos, produto + interno).
- CortexOS e verticais (MedCortex, VetCortex, PsicCortex, NutriCortex) — pós-MVP.

## 2. Escopo do MVP

Construir o **núcleo do NAF SDK**. CortexOS + verticais ficam fora deste repositório.

### Requisitos funcionais

- CRUD de Agents.
- Sessions + Messages.
- Workflows + Steps.
- Skills (registro).
- Memória nos **quatro stores** (Postgres + Redis + Qdrant + Neo4j).
- ToolCalls via MCP.
- Events (auditoria/telemetria).
- Endpoints `/v1/*` + `/health` + `/ready`.

### Requisitos não-funcionais

- Multi-tenant com RLS no Postgres.
- Runtime determinístico (LangGraph).
- LLM providers trocáveis (OpenRouter).
- Observabilidade (Langfuse).
- Self-host em Docker.
- Contratos versionados.

## 3. Fases de build

| Fase | Entrega | Issues |
|---|---|---|
| **F0 — Bootstrap** | FastAPI + LangGraph + Docker compose (api+postgres+redis) + `/health` `/ready` | NAPSE-9 |
| **F1 — Tenancy & Auth** | Workspace/tenant, GoTrue + RLS, RBAC | NAPSE-10, 11 |
| **F2 — Núcleo de agentes** | Agent/Session/Message, runtime LangGraph mínimo, 1 agente ponta-a-ponta | NAPSE-15 |
| **F3 — Memória** | MemoryItem nos 4 stores, MemorySkill, retrieval híbrido, planos system/tenant | NAPSE-14 |
| **F4 — Skills & Workflows** | SDK skills (Context/Search/Tooling/Audit/Policy), Workflow/Step, runner | NAPSE-26 |
| **F5 — Conversation & Tools** | Tooling via MCP (Evolution/WhatsApp adiado) | NAPSE-13 ajustar |
| **F6 — Observabilidade & Governança** | AuditSkill, eventos, Langfuse, GovernanceCortex base | NAPSE-16 ajustar |
| **F7 — Endpoints & contratos** | `/v1/*` completos, versionamento de skills/workflows, contratos MCP | NAPSE-27 |
| **F8 — Dogfooding** | Operar a própria Napse (NOF/Napse Core) sobre o SDK; **Agente de Gestão do Conhecimento** | NAPSE-28 |

Ordem: `F0 → F1 → F2 → { F3 · F4 · F5 } → F6 → F7 → F8`.

CortexOS/verticais só após F8.

### MVP cuts explícitos

- **Adiar**: SchedulerSkill e implementação de adapters concretos como Evolution/WhatsApp.
- **Incluir desde o início**: os 4 datastores, GoTrue, Langfuse.
- **Não entra neste repo**: código/IaC de CortexOS, MedCortex, ClinicCortex (nome morto), verticais.

## 4. Coreografia das skills (Napse Core)

### Em toda fase
- Início: `/context-pack` + `/memory-retrieve`.
- Fim: `/review-gate` + `/checkpoint` + `/session-summarize` + `/handoff` + `/memory-write`.

### Backlog & organização
- `/triage` antes de cada fase; `/state-sync` contínuo; `/trace-task` por task.

### Execução
- Harness montado no **início da F2** (antes de codar agentes); `/tdd` + `/eval-suite` rodam sobre o harness.
- `/prototype` em peças de UX/risco; `/improve-codebase-architecture` após cada milestone.

### Governança
- `/policy-guard` + `/scope-enforcer` durante toda a execução.
- `/adr-sync` a cada decisão arquitetural.

### Orquestração multiagente
- `/agent-route`, `/workflow-compose`, `/agent-delegate`, `/agent-supervisor` em F2 e F4.

### Observabilidade & qualidade
- `/eval-suite` contínuo a partir de F2.
- Evals são obrigatórios por agente: sem manifesto, casos, baseline e PASS, o agente não pode ser ativado ou liberado.
- `/execution-trace` em F4+; `/token-audit` pós-F6; `/failure-analysis` + `/recovery-plan` em incidentes.

### Release & runtime
- `/release-orchestrate`, `/runtime-monitor`, `/retry-strategy` (F6+), `/event-listener` (F4+).

## 5. Princípio do dogfooding

A operação interna (NOF, operacionalizado pelo Napse Core) roda sobre o NAF SDK. **Validar o conceito antes de construir; organizar a casa antes de vender.**

A partir da F2, o próprio desenvolvimento passa a dogfoodar o Napse MCP.

## 6. Tools, CLI, frontend e visibilidade do usuário

- O núcleo implementa contratos e mecânica genérica de Tool/Connector via MCP.
- WhatsApp/Evolution e outros canais são adapters substituíveis planejados, mas configurados posteriormente.
- **Napse Digital Desktop** é o control plane visual primário para comando, supervisão, progresso, estado, pendências, auditoria e aprovações.
- **NAF CLI** é uma superfície técnica para desenvolvimento, diagnóstico, automação e CI; não constitui um segundo produto de control plane.
- APIs e MCP expõem os contratos canônicos consumidos pelo Desktop, CLI e agentes; nenhuma superfície implementa orquestração paralela.

## 7. Continuidade entre sessões

Toda sessão termina com cache checkpoint obrigatório em `.napse/`. O mínimo é
atualizar `progress.md` e `context/sources.yaml`; decisões e aprendizados duráveis
também atualizam `memory/LEARNINGS.md` e os contextos relevantes.

Todo agente que encerra uma sessão descreve o próximo agente responsável no
checkpoint: owner, branch, missão, escopo, arquivos/áreas, gates e bloqueios.
Uma task só é `DONE` quando sua branch foi mergeada em `main` e `main` foi
pushada; falha de merge/push vira bloqueio explícito para o próximo agente.

## 8. Relação com Chavess

O NAF SDK é um framework geral de agentes: cria, compõe, executa e avalia agentes
para diferentes domínios, não apenas engenharia de software.

Chavess é uma toolkit especializada de engenharia de software que pode ser
registrada como conjunto de ferramentas/capacidades para um coding agent criado
pelo NAF. Ela oferece operações de projeto, missão, tarefa, execução, gates e
avaliação de código. Não substitui o runtime geral do NAF, não define a arquitetura
de todos os agentes e não é o control plane do Napse Digital.

O NAF deve consumir Chavess por um adapter de ferramentas com contratos explícitos.
A integração não deve duplicar o lifecycle geral de agentes do NAF nem tornar os
agentes de pesquisa, mídia ou operações dependentes de Chavess.

## 9. Dynamic workflows e telas de referência

As telas de integrações, orquestração, fluxos e chat do agente são compatíveis
com a direção do produto, mas dependem de contratos e runtime que ainda estão
em construção. O primeiro corte foi entregue com contratos públicos mínimos e
seis padrões LangGraph determinísticos, sem frontend no monorepo e sem
dependência de LLM para esta fase.

O frontend continua contract-first; CLI e frontend devem visualizar os mesmos
contratos de agentes, workflows, tools, memória, eventos e evals. Adapters
concretos como WhatsApp/Evolution continuam posteriores.

## 10. F0 multiagente e control planes

A partir de 2026-06-05, a implementação foi dividida entre agentes:

- **Codex** executa backend/API, CLI, MCP, CI/CD, memória, contratos e serviços core.
- **Claude Code** executa somente frontend/control plane visual.

O frontend deve usar linguagem de produto Napse, não o nome interno `NAF SDK`.
O nome `NAF SDK` permanece em CLI/backend interno e documentação técnica.

Criação de agentes no framework exige:

- manifesto de eval por agente;
- casos, baseline, thresholds e último resultado PASS antes de ativação;
- checkpoint e lock para ações sensíveis;
- separação entre contrato de agente, workflow, tool, memória e evento;
- consumo dos contratos canônicos do core/API/MCP, sem shapes paralelos.
