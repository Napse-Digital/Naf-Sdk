# F4 — Agent Workflow & Skills Engine

- **Status:** IN_PROGRESS
- **Macro-sprint:** F4
- **Rebaseline remoto:** 2026-12-02
- **Baseline `main`:** `652fb6f80262ab4d81500e629b0d69f8ca41fa56`
- **F4.0:** desenho, fronteiras e decomposição concluídos; ver pendências locais/externas abaixo
- **Próxima entrega:** F4.3 / Task 3.2 — Compiler pattern-driven para LangGraph (em validação)
- **Fonte canônica:** este conjunto de arquivos em `.napse/missions/`

## Objetivo

Materializar no `packages/core` uma camada uniforme de seis SDK Skills e um motor de workflows pattern-driven compilado para LangGraph, com estado de execução persistente em PostgreSQL, auditoria durável, tracing LangSmith opt-in e superfícies REST/MCP/CLI coerentes.

O resultado deve executar localmente, aceitar adapters determinísticos e operar sem chave de LLM ou rede externa nos testes. Integrações externas só podem ser chamadas quando explicitamente configuradas e autorizadas.

## Definição do sprint

O sprint macro F4 é dividido em cinco missões executáveis, mantendo a regra Chavess de no máximo nove tasks atômicas por missão:

| Missão | Escopo | Tasks | Documento |
|---|---|---:|---|
| F4.1 | Contratos, schemas, registry e contexto | 4 | [F4.1](F4.1-skill-contract-and-registry.md) |
| F4.2 | Seis SDK Skills | 6 | [F4.2](F4.2-six-core-skills.md) |
| F4.3 | Workflow Compiler e Runner | 4 | [F4.3](F4.3-workflow-compiler-runner.md) |
| F4.4 | Persistência, REST, MCP e CLI | 5 | [F4.4](F4.4-persistence-and-surfaces.md) |
| F4.5 | Worker, matriz de testes, resiliência e homologação | 5 | [F4.5](F4.5-integration-and-validation.md) |

F4.1 (4/4), F4.2 (6/6) e F4.3 / Task 3.1 estão concluídas e integradas em `main`; F4.2 foi fechada pela PR #12 (`652fb6f`) e Task 3.1 pela PR #13 (`f3b6f4c`). A próxima fatia ativa é F4.3 / Task 3.2 — compiler pattern-driven que reutiliza os seis builders LangGraph existentes.

As tasks 0.1 e 0.2 pertencem ao rebaseline F4.0 e não entram na fila ativa de implementação. F4.0 fechou a análise remota e a decomposição; a inspeção/limpeza de worktrees locais e a atualização dos trackers externos permanecem pendentes de acesso local e de ferramentas externas.

## Fronteiras arquiteturais obrigatórias

### `.napse/` — fonte canônica durável do NAF

- Missões, requisitos, decisões, handoffs, checklists de aceitação e evidências duráveis permanecem versionados em `.napse/`, `docs/`, contratos de código e histórico Git.
- `.napse/missions/F4-*.md` define o escopo das missões F4.
- `.napse/tasks/` continua sendo espelho 1:1 de issues Linear identificadas. Não criar IDs NAPSE fictícios nem converter nomes de tasks em IDs Linear.
- O progresso ativo fica em `.napse/progress.md`; o índice de fontes e estado de sincronização fica em `.napse/context/sources.yaml`.

### `.chavess/` — projeção operacional descartável

- Chavess é harness opcional de engenharia; não é runtime NAF, agent factory, registry de identidade ou requisito do produto.
- Seu SQLite, filas, tasks geradas, runs, checkpoints e contexto local são estado operacional descartável.
- O harness pode espelhar as cinco missões e suas tasks executáveis, mas cada registro deve referenciar o documento canônico em `.napse/missions/`.
- Remover/recriar `.chavess/` não pode apagar requisitos, decisões, contratos, memória persistente ou evidências da F4.
- Não versionar `.chavess/`. Não mover especificações canônicas para `.chavess/tasks/`.

### Ownership do produto NAF

- `packages/core` é o dono das SDK Skills, contratos de workflow, compilação e runtime.
- `apps/api` é adapter REST fino; não contém lógica de execução de skills/workflows.
- `apps/mcp` deriva da API/operation IDs e não cria contratos paralelos.
- `packages/cli` é superfície fina sobre os mesmos contratos e serviços.
- `apps/worker` executa jobs locais assíncronos; não redefine a semântica do Workflow Runner.
- `packages/napse-core` e Chavess continuam limitados ao harness build-time e à integração opcional de engenharia. Não implementar as seis SDK Skills nesse pacote.

## Reuso obrigatório — estado encontrado no rebaseline

- Contratos atuais: `packages/core/src/naf_sdk/contracts/models.py` contém `WorkflowDefinition`, `WorkflowStep`, `WorkflowRun`, `WorkflowPattern`, `WorkflowStepKind` e `WorkflowRunStatus`.
- Builders já existentes em `packages/core/src/naf_sdk/runtime/patterns.py`:
  - `create_classify_and_act_graph`
  - `create_fanout_and_synthesize_graph`
  - `create_adversarial_verification_graph`
  - `create_generate_and_filter_graph`
  - `create_tournament_graph`
  - `create_loop_until_done_graph`
- Memória: reutilizar `memory/store.py`, `memory/factory.py`, `memory/services.py`, `memory/embeddings.py`, `memory/search.py`, `memory/context_pack.py` e adapters de `packages/connectors`.
- Política existente: reutilizar e evoluir `memory/policies.py` e as policies/configs em `.napse/policies/`; não criar um segundo policy engine.
- Eventos: reutilizar os contratos `Event`/`EventType` e a infraestrutura relacional existente.
- Conectores/ferramentas: reutilizar o registry de `packages/connectors`; ToolingSkill não deve implementar transporte MCP outbound nesta missão.
- APIs atuais `GET /v1/workflows` e `GET /v1/workflows/patterns` permanecem read models; a execução será adicionada sem alterar seu comportamento.

## Requisitos técnicos não negociáveis

### Skills

- Seis skills: Context, Memory, Search, Policy, Audit e Tooling.
- Contrato genérico com metadata identificável/versionada, schemas Pydantic estritos, contexto por passo, resultado uniforme, erros tipados e policy hooks.
- `SkillRegistry` deve ser instanciável/injetável por runtime. É proibido singleton global mutável.
- Contexto congelado precisa de imutabilidade efetiva também para mapas/listas aninhados; `frozen=True` sozinho não é suficiente.
- O caminho de execução não pode engolir exceções: erro estruturado, causa original preservada e detalhes sensíveis redigidos.
- Verificações de policy são obrigatórias; operações com efeitos colaterais, custo ou egress devem falhar de forma fechada quando não houver autorização explícita.

### Memória híbrida e RAG

- PostgreSQL/NAF Memory mantém a fonte relacional de verdade.
- Qdrant fornece recuperação vetorial; Neo4j fornece expansão/relacionamentos de grafo; Redis permanece cache, locks e estado curto operacional.
- `hybrid_search()` deve ser o caminho compartilhado de retrieval — a SearchSkill não cria indexador ou pipeline paralelo.
- Memória de longo prazo (MemoryItems, preferências/aprendizados) é distinta do checkpoint de curto prazo do estado LangGraph.
- Checkpoints do grafo devem usar PostgreSQL existente via `PostgresSaver`/equivalente, sem novo engine. Redis cache não é substituto para checkpoint durável.
- `WorkflowDefinition` deve passar a declarar configuração tipada de retrieval/RAG: estratégia, referências de fontes vetoriais, filtros, top-k, limiar/hiperparâmetros e expansão de grafo. URLs, tokens, API keys, credenciais e clientes não entram no contrato; são injetados no runtime.
- Retrieval vetorial/híbrido deve respeitar tenant, trust level, status/freshness e políticas existentes.

### Policies, auditoria e tracing

- PolicySkill é fachada sobre o mecanismo unificado de policies; pode ampliá-lo para limites de custo, prompt injection, trust/freshness e egress, mas não cria uma segunda fonte de verdade.
- AuditSkill persiste eventos/proveniência no registro local do NAF. Traces não substituem auditoria durável.
- LangSmith tracing deve ser opt-in/configurável. Quando habilitado, configurar via integração oficial LangGraph/LangSmith ou SDK equivalente; quando desabilitado, o NAF continua executando e mantendo auditoria local.
- LangSmith não é banco primário de WorkflowRun/Event. Não registrar secrets, credenciais, prompts sensíveis ou payloads não redigidos nos traces.
- OpenTelemetry pode ser usado para correlação multi-processo quando necessário; não é motivo para duplicar pipelines de auditoria/tracing.

### Workflow e execução

- Topologia permanece pattern-driven; edges são derivados dos seis builders e não persistidos como DAG livre.
- O compilador valida o contrato e traduz WorkflowStepKind para skills/adapters compatíveis.
- Estados globais: `pending → running → succeeded | failed | blocked | cancelled`; estado por step deve ser observável e persistível.
- Testes devem rodar com clocks, stores, embeddings, retrievers, tools, policies e tracer injetáveis; nenhum segredo/LLM/rede externa é requisito para CI.
- Worker, API, MCP e CLI chamam o mesmo core; nenhuma superfície contém uma implementação alternativa do runner.

## Definition of Done do macro-sprint F4

- [ ] Seis SDK Skills registradas no registry injetável e cobertas por testes de contrato.
- [ ] Input/output schemas estritos, contexto efetivamente imutável, erros tipados e policies obrigatórias.
- [ ] Context/Memory/Search/Policy/Audit/Tooling reutilizam os serviços e adapters existentes.
- [ ] Memória curta por checkpoint PostgreSQL e memória longa NAF Memory sem duplicação de persistência.
- [ ] WorkflowDefinition inclui RAG/retrieval tipado e referências vetoriais sem segredos.
- [ ] Os seis padrões existentes compilam e executam via Runner.
- [ ] WorkflowRun e estado por etapa são persistidos/recuperáveis em PostgreSQL; eventos de auditoria são consultáveis localmente.
- [ ] Traces LangSmith são enviados somente quando configurados/opt-in; modo sem tracing externo continua suportado.
- [ ] POST de execução, consultas de progresso, paridade REST↔MCP e `naf workflows run` consomem os mesmos contratos.
- [ ] Worker assíncrono é idempotente, observável e resiliente a restart/timeouts.
- [ ] Matriz dos seis padrões × seis skills coberta por cenários determinísticos (pares incompatíveis devem ser explicitamente declarados/validados).
- [ ] Frontend só abandona mocks depois do congelamento dos contratos.
- [ ] Gates do repo passam, incluindo os aplicáveis de lint, format, Pyright, unit, integration, contract, RLS, E2E e evals.
- [ ] PR revisado e merge seguro em `main`; checkpoint `.napse/progress.md` e `.napse/context/sources.yaml` atualizado.

## F4.0 — conclusão e pendências honestas

**Concluído nesta etapa:** inspeção do `main` remoto (`df0b144a7854a66de45ef21a932091366f6db4a9`), verificação da fronteira Chavess/NAF, inventário dos contratos/builders/memória/policies e decomposição das cinco missões com critérios de aceitação.

**Ainda não verificado/registrado:** estado real dos worktrees e arquivos locais não rastreados; execução da fila no SQLite local do Chavess; atualização de Notion/Linear. O acesso GitHub remoto não lê o filesystem/SQLite local, as páginas Notion canônicas consultadas retornaram `NOT_FOUND`, e não há ferramenta Linear disponível nesta sessão. Não declarar limpeza local, sync externo ou registro operacional local como concluídos.

**Portão para iniciar F4.1:** executar `git worktree list`, `git status --short --branch` e `git log --left-right --oneline main...<branch-local>`; não executar `git clean -fd` indiscriminadamente. Classificar primeiro arquivos não rastreados e remover apenas caches/artefatos comprovadamente regeneráveis. Em seguida, inicializar/auditar Chavess localmente e registrar F4.1–F4.5 como projeções operacionais apontando para estes documentos.
