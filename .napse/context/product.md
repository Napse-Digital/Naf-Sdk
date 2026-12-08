# Contexto de Produto — NAF SDK

> Síntese do contexto de produto mantida em sincronia com as especificações e decisões versionadas no GitHub.

## 1. O que é

**NAF SDK** (Napse Agent Framework) é o framework fundacional de criação e orquestração de agentes da Napse. **Infra interna agora**, com contratos *public-ready* para virar produto (Cortex) depois.

Tudo que tem IA na Napse roda sobre o NAF SDK:
- Agentes internos da Napse (dogfooding).
- Napse Agents (autônomos, produto + interno).
- CortexOS e verticais (pós-MVP).

## 2. Escopo do MVP

Construir o **núcleo do NAF SDK**. CortexOS + verticais ficam fora deste repositório.

### Requisitos funcionais
- CRUD de Agents.
- Sessions + Messages.
- Workflows + Steps.
- Skills (registro).
- Memória nos quatro stores (Postgres + Redis + Qdrant + Neo4j).
- ToolCalls via MCP.
- Events (auditoria/telemetria).
- Endpoints `/v1/*` + `/health` + `/ready`.

### Requisitos não-funcionais
- Multi-tenant com RLS no Postgres quando aplicável à distribuição do SDK.
- Runtime determinístico (LangGraph).
- LLM providers trocáveis.
- Observabilidade.
- Contratos versionados.

## 3. Fases de build

| Fase | Entrega |
|---|---|
| F0 — Bootstrap | FastAPI + LangGraph + local health/readiness |
| F1 — Tenancy & Auth | Workspace/tenant, roles e permissões |
| F2 — Núcleo de agentes | Agent/Session/Message e runtime mínimo |
| F3 — Memória | MemoryItem e adapters |
| F4 — Skills & Workflows | SDK skills, Workflow/Step e runner |
| F5 — Conversation & Tools | Tooling via MCP |
| F6 — Observabilidade & Governança | Eventos, métricas e policy |
| F7 — Endpoints & Contratos | Contratos públicos completos |
| F8 — Dogfooding | Operar a própria Napse sobre o SDK |

CortexOS/verticais só após F8.

## 4. Identidade, construção e ciclo de vida dos agentes

O NAF SDK é a autoridade para identidade, definição, construção, configuração,
capacidades, runtime, governança e memória persistente dos agentes. Nenhuma
identidade ou capacidade de agente depende de Chavess, de um diretório local de
harness ou de um banco operacional temporário. Use skills Napse Core quando
materializadas; não invente skills.

## 5. Princípio do dogfooding

A operação interna (NOF, operacionalizado pelo Napse Core) roda sobre o NAF SDK.
Validar o conceito antes de construir; organizar a casa antes de vender.

## 6. Tools, CLI, frontend e visibilidade do usuário

- O núcleo implementa contratos e mecânica genérica de Tool/Connector via MCP.
- WhatsApp/Evolution e outros canais são adapters substituíveis posteriores.
- **Napse Digital Desktop** é o control plane visual primário para comando,
  supervisão, progresso, estado, pendências, auditoria e aprovações.
- **Napse Digital Web** é uma interface alternativa, servida localmente, que
  compartilha contratos e comportamento com o Desktop.
- **NAF CLI** é uma superfície técnica independente para desenvolvimento,
  diagnóstico, automação e CI.

## 7. Continuidade entre sessões

Toda sessão de trabalho deve preservar o estado durável em `.napse/`, incluindo
progresso, fontes, decisões e aprendizados. Contexto temporário de ferramentas
de engenharia pode ser reconstruído ou descartado sem perda do estado canônico.

## 8. Relação com Chavess

O NAF SDK é o framework geral responsável por identidade, construção, composição,
execução, avaliação e governança de agentes para diferentes domínios.

Chavess é uma ferramenta opcional e especializada de engenharia de software.
Agentes de engenharia podem utilizá-la para organizar projetos, missões, tarefas,
execuções, quality gates e avaliações de código. Ela não cria nem define agentes,
não é requisito para desenvolver ou executar o NAF, não substitui o runtime geral
e não é o control plane do Napse Digital. Se Chavess for removido, o NAF e seus
agentes continuam íntegros e operacionais.

## 9. Modelo de execução do Napse Digital

Napse Digital é exclusivamente local. Desktop, Web local, NAF API, workers,
orquestração, agentes, coding runtimes, persistência, memória operacional,
logs e histórico são executados na máquina do usuário. Não existe modo de
execução hospedado/remoto do Napse Digital.

O produto pode estabelecer conexões externas iniciadas localmente quando
configuradas e autorizadas pelo usuário: GitHub, OpenRouter, APIs Anthropic
(Claude), OpenAI e outros providers compatíveis. Ollama utiliza sua API local.

Codex e Claude Code são runtimes locais de coding agents, não model providers.
A arquitetura mantém Model Provider Registry e Coding Agent Runtime Registry
separados. Chamadas externas de inferência podem transmitir prompts, contexto e
artefatos ao fornecedor escolhido; o egress deve ser explícito, visível e
revogável. Não há fallback silencioso do local para cloud.

## 10. Relação Desktop/Web/NAF

Desktop e Web são duas interfaces do mesmo control plane local. Elas não
implementam orquestração paralela: consomem os contratos da API local e os
serviços do NAF. O NAF permanece utilizável sem Electron e sem abrir a UI.
