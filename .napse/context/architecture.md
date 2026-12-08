# Contexto de Arquitetura — NAF

**Revisado em:** 2026-12-08  
**Baseline remota:** `main` — `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`.

## 1. Visão por responsabilidade

```text
NOF (metodologia)
  └─ especifica regras, processos, gates e critérios
Coordinator / Napse Core (build time)
  └─ planeja e coordena missões de construção sob policy
NAF (framework/runtime)
  ├─ contratos e schemas
  ├─ memória governada
  ├─ skills e conectores
  ├─ workflows pattern-driven
  └─ mecanismos de execução
Napse Digital Desktop (control plane humano)
  └─ observa, coordena, revisa e autoriza
Chavess (opcional)
  └─ toolkit especializada para coding agents
CortexOS (futuro)
  └─ só recebe componentes repetidos, estáveis e avaliados
```

## 2. Implementação atual

- Contratos Pydantic em `packages/core/src/naf_sdk/contracts/`.
- Skills em `packages/core/src/naf_sdk/skills/`: Context, Memory, Search, Policy, Audit e Tooling.
- Seis builders LangGraph determinísticos em `runtime/patterns.py`.
- `WorkflowCompiler` em `runtime/compiler.py`, integrado pela PR #14.
- RetrievalConfig e resolução de adapters lógicos, integrados pela PR #13.
- Memória relacional Postgres, Redis para estado curto, adapters Qdrant/Neo4j e hybrid retrieval.
- EventStore Postgres e migrations/RLS.
- FastAPI e CLI com superfícies parciais/read models.
- MCP com descritores derivados de operation IDs; servidor MCP real não está comprovado como ligado.
- Web local com telas e estados ainda em evolução; mocks permanecem em superfícies específicas.
- Chavess vendorizado em `tooling/chavess/`, opcional e restrito à engenharia de software.

## 3. Integrações e lacunas

| Área | Estado |
|---|---|
| Auth / API keys / principal | Não implementado ponta a ponta |
| Router LLM geral / OpenRouter | Não implementado no core |
| MCP SDK server / transportes | Descritores e paridade existem; binding real pendente |
| Evals runner geral | Parcial; não assumir gate universal |
| Langfuse tracing | Infra no Compose; adapter/trace NAF não comprovado |
| WorkflowRun/WorkflowStepRun lifecycle | Próxima task F4.3 Task 3.3 |
| DI/factories determinísticos e cenários E2E dos seis patterns | F4.3 Task 3.4 pendente |
| Persistência/superfícies e integração completa | F4.4/F4.5 planejadas |

## 4. Memória e persistência

- Postgres é a fonte transacional dos MemoryItems e eventos.
- Redis é estado efêmero: cache, sessão curta e locks.
- Qdrant é fonte vetorial auxiliar e configurável.
- Neo4j é store relacional de grafo auxiliar com expansão limitada.
- Git é a autoridade de documentos, decisões, specs e procedimentos versionados.
- A memória vetorial não substitui revisão, proveniência nem autoridade documental.

## 5. Providers e segurança

Providers de inferência, coding runtimes e MCP são fronteiras diferentes. Provedores/modelos são selecionados por execução; não pertencem à identidade do agente. Sem fallback silencioso para cloud.

RLS no Postgres não prova autenticação da API. Ações externas exigem grants/approval, registro e evidência. Conteúdo de origem externa é não confiável. Secrets não entram no Git, logs ou UI.

## 6. Infraestrutura

O Compose atual contém Postgres, Redis, Qdrant, Neo4j, ClickHouse, MinIO e Langfuse. Configurações de desenvolvimento (incluindo defaults/credenciais de exemplo) não são baseline de produção. O Compose e CI provam ambiente de desenvolvimento/integração, não deploy externo.

## 7. Fontes de verdade

- GitHub `Napse-Digital`: specs, arquitetura, ADRs, código, migrations, testes e políticas.
- GitHub Issues/Projects: tarefas e execução.
- `.napse/`: contexto operacional, missões, decisões e continuidade.
- Notion antigo: histórico/material de origem, sem autoridade sobre estado atual.
- Linear: desativado no fluxo atual.

## 8. Estruturas físicas ainda a reconciliar

O NAF contém `apps/desktop`, e há também o repositório `Napse-Digital/napse-digital-desktop`. Ambos foram preservados. A autoridade, o ciclo de release e o mecanismo de sincronização entre essas cópias precisam de decisão explícita; não inferir que são equivalentes.
