# Decisão F4 — Ownership de missões, SDK Skills, memória e workflow

- **Status:** accepted for F4 planning
- **Data:** 2026-12-02
- **Escopo:** NAF SDK / F4
- **Baseline verificado:** `df0b144a7854a66de45ef21a932091366f6db4a9`

## Contexto

A F4 precisa transformar seis capacidades já planejadas em SDK Skills reutilizáveis e executar workflows pattern-driven. O repositório também contém Chavess vendorizado, estado operacional local, memória híbrida e builders LangGraph existentes. Sem uma fronteira explícita, os requisitos poderiam ser gravados somente em arquivos descartáveis, confundidos com skills build-time ou duplicar os caminhos de memória/policy.

## Decisões

1. **Missões canônicas ficam em `.napse/`.** Requisitos, decisões, critérios, status e evidências essenciais devem sobreviver à exclusão de `.chavess/`.
2. **Chavess é projeção operacional opcional.** Pode espelhar as cinco missões F4 e tasks ativas em SQLite/`.chavess/`, mas nunca é a única cópia. Seu estado não é versionado e não define o runtime NAF.
3. **SDK Skills pertencem a `packages/core`.** `packages/napse-core` continua com integração build-time e adapter opcional Chavess; não recebe as seis skills runtime.
4. **Registry é injetável, não singleton global.** Cada runtime/fixture compõe seu registry sem estado cruzado.
5. **NAF Memory permanece unificada.** Postgres é fonte relacional de verdade; Qdrant vetorial; Neo4j grafo; Redis cache/locks/estado transitório. MemorySkill/SearchSkill usam os serviços atuais.
6. **Checkpoint não é memória longa.** Estado serializado do LangGraph usa PostgreSQL existente via PostgresSaver/equivalente, separado de MemoryItems e do ledger de negócio WorkflowRun.
7. **Policies têm um único caminho.** PolicySkill integra e amplia os mecanismos existentes; não replica PromptInjectionDetector, freshness, trust ou policies em outro serviço.
8. **Auditoria e tracing são complementares.** Event/WorkflowRun ficam persistidos localmente. LangSmith é tracing observability opt-in; não substitui registro de auditoria e não é requisito para operação sem rede.
9. **Workflows permanecem pattern-driven.** Compiler reusa os seis builders; edges são derivados, sem editor/persistência de DAG livre.
10. **API/MCP/CLI são adapters do mesmo core.** Não implementam orquestração paralela nem DTOs independentes.

## Consequências

- `.napse/missions/F4-agent-workflow-skills-engine.md` e F4.1–F4.5 são as especificações versionadas.
- A fila Chavess só pode receber projeções que apontem a esses documentos.
- `.napse/tasks/` só espelha IDs reais do Linear; nenhum identificador será inventado.
- F4.0 pode fechar o rebaseline remoto e a decomposição, mas não pode declarar limpeza de worktrees locais, registro SQLite Chavess ou sync Notion/Linear sem evidência dessas operações.
