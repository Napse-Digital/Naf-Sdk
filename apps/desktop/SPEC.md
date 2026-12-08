# NAPSE DIGITAL — PRODUCT & ENGINEERING SPECIFICATION

**Versão:** 1.0.0  
**Data:** 8 de dezembro de 2026  
**Status:** baseline de produto e engenharia para implementação incremental  
**Produto:** Napse Digital Desktop  
**Forma de distribuição:** aplicação desktop Electron  
**Idioma padrão da interface:** português (pt-BR), com internacionalização preparada  
**Fonte arquitetural:** `NAPSE-DIGITAL-MASTER-IMPLEMENTATION-BLUEPRINT-v0.1.md` fornecido pelo fundador e decisões confirmadas nesta conversa.

> **Definição:** Napse Digital é o duplo digital integral da Napse e sua central desktop de observação, coordenação e controle. Ela conecta o modelo organizacional, a operação, o Todo, os projetos, os agentes, os provedores de inteligência, os MCPs, os repositórios Git, as Pull Requests, os resultados, as evidências e a governança em uma representação única e navegável.

---

## 0. Convenções, autoridade e rastreabilidade

### 0.1 Classificação das afirmações

| Marca | Significado |
|---|---|
| **[C] Confirmado** | Decisão explicitamente tomada pelo fundador ou regra inequívoca do blueprint anexado. |
| **[P] Proposta técnica** | Solução de engenharia recomendada para materializar os requisitos. |
| **[H] Histórico** | Estado ou decisão de documento/código anterior; não representa automaticamente o estado atual. |
| **[U] Não verificado** | Requer inspeção técnica ou integração antes de ser tratado como realidade. |

Os requisitos deste documento possuem IDs estáveis (`BR`, `FR`, `NFR`, `UI`, `AC`, `SEC`, `ADR`). Mudanças devem referenciar os IDs afetados.

### 0.2 Hierarquia de autoridade

1. Decisões recentes e explícitas do fundador controlam a direção do produto.
2. O blueprint anexado define o modelo do duplo digital, os invariantes de organização, operação, inteligência, governança e resultado.
3. Esta SPEC traduz essas decisões em requisitos e contratos implementáveis.
4. ADRs registram decisões técnicas que concretizam a SPEC.
5. Código, testes e releases demonstram o que está implementado; uma descrição ou tela não prova implementação.

### 0.3 Decisões consolidadas desta versão

| ID | Decisão | Status |
|---|---|---|
| D-001 | Napse Digital é o duplo digital integral da Napse, não apenas um chatbot ou gerenciador de projetos. | Confirmada |
| D-002 | A aplicação desktop será construída integralmente em Electron. | Confirmada |
| D-003 | Interface operacional inspirada no Linear: compacta, navegável, orientada a tarefas, filtros, estados e detalhes. | Confirmada |
| D-004 | Git é a fonte de verdade de código e artefatos versionáveis; GitHub Issues + Project #1 são a fonte operacional de trabalho e coordenação multi-repositório. | Confirmada |
| D-005 | SQLite local pode persistir estado operacional de execução (runs, eventos, locks e outbox), sem substituir Git ou GitHub como fontes canônicas de seus domínios. | Confirmada |
| D-006 | A interface deve permitir observar agentes de código em execução, conversar com eles e inspecionar sessões, terminais, alterações e resultados. | Confirmada |
| D-007 | A interface deve reunir Todo, tarefas, missões, projetos, repositórios, branches/worktrees, diffs e Pull Requests. | Confirmada |
| D-008 | GitHub deve ser conectável para repositórios, Issues, PRs, commits, checks e revisão. Preferir GitHub App com permissões granulares. | Confirmada |
| D-009 | A aplicação deve acessar provedores locais de modelos, com prioridade de uso local. | Confirmada |
| D-010 | A aplicação também deve aceitar provedores externos, incluindo OpenAI e Anthropic, por adapters substituíveis. | Confirmada |
| D-011 | MCP deve conectar servidores de ferramentas, recursos e prompts locais/remotos; MCP e inferência LLM são camadas distintas. | Confirmada e esclarecida nesta SPEC |
| D-012 | A autoridade sobre a representação e a governança permanece com o controlador humano; permissões podem ser delegadas explicitamente. | Confirmada |
| D-013 | Autonomia é granular por ação, recurso, contexto, limite e período; escala inicial A0–A3. | Confirmada |
| D-014 | A inteligência é avaliada por resultados verificáveis; resultados com aceite humano exigido só ficam aprovados após aprovação explícita. | Confirmada |
| D-015 | O núcleo canônico é comum, mas contextos/projeções são especializados por domínio, projeto e capacidade. | Confirmada |
| D-016 | O painel não pode exibir mock, dado simulado ou estado inferido como dado operacional real. | Confirmada pelo blueprint |
| D-017 | O produto será entregue incrementalmente; a primeira versão não deve fingir que todos os módulos do duplo estão operacionais. | Proposta de implementação |

### 0.4 Resolução de uma tensão do blueprint

A arquitetura separa a autoridade por domínio:

- Git é canônico para código, testes, documentação, ADRs, políticas, schemas e artefatos versionáveis.
- GitHub Issues são os work items canônicos; o GitHub Project #1 é o quadro operacional único de todos os repositórios Napse-Digital.
- Cada Issue pertence ao repositório responsável pelo trabalho. Missões multi-repositório agrupam Issues por relações e um identificador comum; não exigem um repositório central.
- O Desktop conecta vários repositórios ao mesmo Project #1. `.napse/tasks/` é legado em leitura durante a migração; não recebe novas tarefas.
- SQLite local pode persistir runs, checkpoints auxiliares, locks, eventos e outbox. É estado operacional/projeção, não fonte canônica de Issues, Project ou código.
- Sistemas externos continuam donos de seus registros especializados; a Napse Digital referencia e reconcilia essas fontes sem sobrescrita silenciosa.

---

# 1. Produto, objetivos e limites

## 1.1 Problema que o produto resolve

A operação da Napse depende de contexto espalhado, coordenação manual, alternância entre ferramentas e acompanhamento fragmentado do trabalho humano e computacional. A Napse Digital deve integrar a representação da empresa com as superfícies que permitem observar, atribuir, executar, avaliar e governar trabalho.

## 1.2 Objetivos do produto

- **G-01 — Representar:** manter uma representação computacional coerente da identidade, entidades, relações, conhecimento, processos, projetos, recursos e economia da Napse.
- **G-02 — Coordenar:** transformar objetivos e demandas em missões, tarefas, dependências e resultados esperados.
- **G-03 — Executar:** permitir que pessoas e agentes locais/remotos executem tarefas com escopo e autorização.
- **G-04 — Observar:** acompanhar agentes de código em tempo real, incluindo sessão, terminal, ferramentas, arquivos, branches, commits, testes, custos e bloqueios.
- **G-05 — Revisar:** inspecionar diffs, PRs, checks, evidências, riscos e critérios de aceite.
- **G-06 — Integrar:** conectar GitHub, provedores locais/externos, servidores MCP e outros sistemas autorizados.
- **G-07 — Governar:** aplicar identidade, permissões, grants, autonomia, aprovações, auditoria e revogação.
- **G-08 — Aprender:** preservar experiências validadas e promover capacidades reutilizáveis.
- **G-09 — Acumular ativos:** transformar trabalho em artefatos e capacidades que permaneçam sob controle da Napse.

## 1.3 Fora do escopo inicial

- Autonomia irrestrita ou equivalente a A4.
- Substituição automática de todos os sistemas SaaS existentes.
- Microserviços distribuídos sem necessidade demonstrada.
- Banco vetorial/grafo obrigatório no primeiro incremento.
- Um agente único com acesso irrestrito a todos os dados e ferramentas.
- Merge, deploy, comunicação externa ou operação financeira sem grant e policy explícitos.
- Reintrodução de ClinicCortex ou ClinicPilot.
- Tratar funcionalidades descritas nesta SPEC como implementadas antes de testes e evidências.

## 1.4 Perfil de uso

A aplicação será usada pelos controladores/fundadores da Napse para planejar, observar e autorizar a operação; por agentes e workers com identidades e permissões individuais; e por integrações externas com escopos próprios. Não presumir acesso anônimo ou multi-tenant público no primeiro release.

---

# 2. Arquitetura do sistema

## 2.1 Arquitetura de alto nível

```mermaid
flowchart TB
  HUMAN[Controlador humano]
  UI[Electron Renderer / Interface Linear-like]
  PRELOAD[Preload / API tipada e limitada]
  MAIN[Electron Main Process]
  CORE[Core organizacional e operacional]
  GIT[Git Workspace / arquivos canônicos .napse]
  GH[GitHub Adapter]
  MODEL[Model Provider Router]
  LOCAL[Ollama / LM Studio / OpenAI-compatible local]
  CLOUD[OpenAI / Anthropic / outros provedores]
  MCP[MCP Client / Tool Registry]
  AGENTS[Agent & CLI Runtime Adapters]
  POLICY[Authorization / Policy / Approval]
  EVENTS[Event Ledger / Evidence]
  CACHE[(Índices e caches locais reconstruíveis)]

  HUMAN --> UI --> PRELOAD --> MAIN
  MAIN <--> CORE
  CORE <--> GIT
  CORE <--> CACHE
  CORE --> POLICY
  CORE --> EVENTS
  MAIN <--> GH
  MAIN <--> MODEL
  MODEL --> LOCAL
  MODEL --> CLOUD
  MAIN <--> MCP
  MCP --> AGENTS
  MAIN <--> AGENTS
  POLICY --> EVENTS
  AGENTS --> EVENTS
  EVENTS --> GIT
```

## 2.2 Camadas e responsabilidades

| Camada | Responsabilidade | Limite obrigatório |
|---|---|---|
| Electron Main | filesystem, Git, processos, credenciais, IPC, conectores locais | Não expor APIs privilegiadas diretamente ao Renderer |
| Preload | ponte pequena, tipada e allowlisted | Não expor `ipcRenderer`, Node ou APIs genéricas |
| Renderer | UI, navegação, formulários, filtros, visualização e interação | Sem acesso direto a filesystem, segredos ou processo filho |
| Domain Core | contratos, validações e regras de negócio | Não depender de componentes visuais |
| Git Storage | registros canônicos versionados | Sem segredos, sessões transitórias ou dados fora da política |
| Projection/Index | busca, agregações e cache | Reconstruível; jamais autoridade concorrente |
| Integration Plane | GitHub, provedores LLM, MCP, adaptadores externos | Cada conector tem owner, escopo, policy e health |
| Agent Runtime | processos e sessões de agentes | Um agente não herda permissões do fundador |
| Governance Plane | autorização, grants, approval, auditoria | Falha fechada em ações sensíveis |
| Evidence/Evaluation | resultados, provas, testes, evals e aceite | Executor não é único avaliador do próprio resultado |

## 2.3 Conceitos organizacionais/técnicos preservados

Os nomes e responsabilidades registrados no histórico não devem ser confundidos:

- **NOF:** metodologia que define como uma ideia/demanda vira especificação, execução e estado confiável; não é runtime.
- **Napse Core:** processo/harness de construção, gates e sincronização; pode materializar regras NOF.
- **NAF ou runtime selecionado:** camada que executa agentes/workflows; sua reutilização depende do Gate G0.
- **Coordinator:** planeja, decompõe e roteia missões dentro das policies; não é autoridade e não executa automaticamente toda operação.
- **Napse Digital Desktop:** superfície de controle/observabilidade e integração do duplo; não é sinônimo de NAF, NOF ou Napse Core.

O snapshot histórico consultado no blueprint identificava o repositório `Napse-Digital/Naf-Sdk` e código presente em junho de 2026, mas o estado atual/execução produtiva não foi verificado. Não incorporar o NAF como baseline aprovada sem auditoria.

## 2.4 Stack técnica aprovada para o scaffold

| Área | Decisão desta base | Observação |
|---|---|---|
| Desktop | Electron 45.5.0 stable | Versão estável observada em 26/11/2026; atualizar só após testes. |
| Build desktop | electron-vite 6 | Build isolado de main, preload e renderer. |
| UI | React 19 + TypeScript | UI compacta inspirada no Linear. |
| Linguagem | TypeScript | Contratos compartilhados; schemas validados em runtime. |
| Persistência canônica | Git + Markdown/YAML/JSON/JSONL | Conteúdo navegável, versionável, exportável e editável. |
| Git | Git CLI via `execFile`/argumentos tipados | Sem executar strings de shell montadas a partir de conteúdo do usuário. |
| Credenciais locais | Electron `safeStorage` | Nunca em Git, logs, renderer ou prompts sem necessidade/policy. |
| Model providers | adapters próprios, APIs HTTP oficiais/compatíveis | Provedores substituíveis; chamadas saem pelo Main. |
| MCP | SDK TypeScript oficial v2, cliente e transportes suportados | Introduzir depois de validar a compatibilidade e os transportes necessários. |
| Empacotamento | electron-builder | NSIS/portable Windows; DMG/ZIP macOS; AppImage/DEB Linux. |
| Testes | Vitest + testes IPC/integração + E2E | Cobertura por contrato, regra e tela. |

A seleção de Electron 45.5.0 foi feita por ser release estável em 24/11/2026. As recomendações de segurança Electron exigem isolamento de contexto, sandbox, Node desabilitado no Renderer, CSP restritiva e validação da origem dos IPCs. Fontes oficiais estão em `docs/architecture/REFERENCES.md`.

## 2.5 Topologia desktop

- Uma instância local da aplicação por perfil de usuário.
- Main process concentra filesystem, processos, Git, autenticação e providers.
- Renderer carrega somente assets locais empacotados; não executar conteúdo remoto como aplicação.
- Janelas adicionais (diff, terminal, PR detail) devem compartilhar contratos e autorização; não abrir renderer privilegiado sem validação.
- A aplicação deve continuar abrindo sem rede e sem provedor LLM; módulos desconectados exibem estado offline.
- Conexões externas são opcionais e controladas individualmente.

---

# 3. Fonte de verdade, Git e workspace

## 3.1 Modelo de repositórios

[ P ] A aplicação deve suportar:

1. **Organizational Repository:** repositório canônico privado da Napse, com `.napse/`, estratégia, projetos, tarefas, missões, decisões, políticas, specs e registros organizacionais versionáveis.
2. **Code Repositories:** um ou mais repositórios de software monitorados pela Napse Digital. Cada código continua sob seu próprio Git remote e regras.
3. **Reference Repositories:** repositórios/documentos somente leitura, quando necessário.

O primeiro workspace selecionado pode ser o repositório canônico, mas a arquitetura não pode pressupor que código de produto e registros organizacionais devam viver num único monorepo.

## 3.2 Estrutura canônica recomendada

```text
.napse/
├── organization.yaml
├── README.md
├── constitution/
│   ├── identity.md
│   ├── principles.md
│   └── governance.md
├── strategy/
│   ├── objectives/
│   └── decisions/
├── projects/
│   └── <project-id>/project.md
├── customers/
│   └── <customer-id>/profile.md
├── tasks/
│   └── task_<id>.md
├── missions/
│   └── mission_<id>.md
├── workflows/
│   └── <workflow-id>.yaml
├── agents/
│   └── <agent-id>/agent.yaml
├── providers/
│   └── model-profiles.yaml
├── mcp/
│   └── servers.yaml
├── decisions/
│   └── DEC-<id>.md
├── policies/
│   └── <policy-id>.yaml
├── knowledge/
│   ├── sources/
│   ├── claims/
│   └── memory/
├── assets/
│   └── <asset-id>/asset.yaml
├── events/
│   └── YYYY/MM/events.jsonl
├── evidence/
│   └── <result-id>/manifest.yaml
└── schemas/
    └── *.schema.json
```

Pastas podem ser introduzidas conforme a primeira fatia de produto. O scaffold inicial cria somente as pastas mínimas necessárias.

## 3.3 Regras de persistência Git

- `BR-GIT-001`: Novos work items são Issues no repositório responsável e entram no GitHub Project #1; `.napse/tasks/` é legado em leitura durante a migração.
- `BR-GIT-002`: IDs de Issues, Projects, missões e runs são estáveis e preservados nas relações/eventos.
- `BR-GIT-003`: Alterações de código/documentação afetam o working tree; mudanças de tarefa são refletidas pelo GitHub e reconciliadas no Desktop.
- `BR-GIT-004`: A aplicação não faz commit automático por padrão. O controlador decide quando criar commits, a menos que uma policy explícita habilite automação para uma classe delimitada.
- `BR-GIT-005`: Work items devem ser fechados/arquivados logicamente no GitHub; não apagar Issues para limpar o board.
- `BR-GIT-006`: Cache local de tarefas é reconstruível a partir de Issues/Project; estado operacional é recuperado por ledger/checkpoints locais conforme política de retenção.
- `BR-GIT-007`: Mudanças conflitantes devem ser sinalizadas e resolvidas; nunca sobrescrever silenciosamente.
- `BR-GIT-008`: Agentes concorrentes que escrevem código devem usar branch/worktree isolada, um escritor por worktree.
- `BR-GIT-009`: O repositório deve ser privado por padrão durante desenvolvimento interno. Dados de clientes, PII e segredos só entram em Git quando houver política e base autorizadora.
- `BR-GIT-010`: Arquivos locais, credenciais, logs transitórios e artefatos grandes devem ficar fora do versionamento ou ser armazenados em storage aprovado com referência/hash.
- `BR-GIT-011`: A UI deve informar branch, working tree, staged, unstaged, untracked, ahead/behind e conflitos quando disponíveis.
- `BR-GIT-012`: Antes de sincronizar, rebasear ou aplicar alterações externas, mostrar diff e preservar a possibilidade de rollback.

## 3.4 Contrato mínimo de Issue executável

Cada Issue deve conter objetivo e contexto, repositório responsável, owner, prioridade, critérios de aceite verificáveis, dependências, `mission_id` quando multi-repositório, nível de risco, perfil de entrega (`rapid|standard|strict`), disposição de PR (`none|draft|required|multi_repo`), plano de qualidade, ambientes afetados e approvals/grants necessários.

O intake é primeiro um rascunho sem escrita. O sistema classifica cada tarefa e apresenta o plano; só então cria Issue(s) e adiciona itens ao Project #1 após confirmação humana ou grant de intake previamente delimitado. Tarefas antigas em `.napse/tasks/` permanecem legíveis durante a migração, mas não são o destino de novas tarefas.

## 3.5 Concorrência e conflitos

- Todo write é validado contra versão/hash lida.
- Missões multi-repositório são decompostas em Issues por repositório e executadas como DAG de dependências.
- Uma Issue não pode ter dois runs escritores ativos; cada run de código usa worktree isolada e lock com lease/heartbeat.
- Vários runs podem trabalhar em paralelo no mesmo repositório somente em worktrees separadas e sem sobreposição de ownership de paths.
- Scheduler aplica limites por provider/modelo, CPU/RAM e prioridade; saturação gera fila, não processos descontrolados.
- Conflitos de merge não são resolvidos silenciosamente por LLM. O agente pode diagnosticar e propor resolução, mas mudanças semânticas ou risco de perda exigem aprovação.
- A aplicação detecta mudanças externas de HEAD e reconcilia antes de escrever.

---

# 4. Modelo organizacional e operacional

## 4.1 Domínios representados

| Domínio | Entidades iniciais |
|---|---|
| Organization & People | Organization, Principal, HumanMember, Role, Team, Permission |
| Customer & Market | Customer, Contact, Lead, Opportunity, Offer, Contract, Interaction |
| Strategy | Objective, StrategicTheme, Decision, Policy, Risk |
| Delivery | Demand, Discovery, Requirement, EconomicAnalysis, SolutionArchitecture, Project, Mission, Task, Deliverable |
| Operations | ProcessDefinition, ProcessRun, WorkflowDefinition, WorkflowRun, Step, Resource |
| Intelligence | Agent, AgentVersion, Capability, Skill, ModelProfile, Tool, ToolExecution, AgentRun |
| Knowledge | KnowledgeItem, Claim, Source, Document, ContextPack, MemoryItem |
| Result & Evidence | ResultDefinition, ResultRecord, Evidence, Evaluation, Approval |
| Finance | CostItem, RevenueItem, Invoice, Payment, Budget, MarginSnapshot |
| Reliability | Incident, Error, Alert, Trace, AuditEvent, IntegrationHealth |
| Assets | CapabilityAsset, Component, Playbook, Template, ProductModule, PromotionRecord |
| Analytics | MetricDefinition, MetricObservation, KPI, Forecast, Scorecard |

## 4.2 Relações fundamentais

`Customer → Opportunity → Demand → Discovery → Requirement → EconomicAnalysis → SolutionArchitecture → Project → Mission → Task → WorkflowRun → AgentRun/ToolExecution → Deliverable → ResultRecord → Evidence → Approval → ObservedOutcome`.

A interface deve permitir navegar essas relações em qualquer sentido sem criar cópias concorrentes da mesma entidade.

## 4.3 Pipeline de produção Napse

```text
Problema empresarial
→ Demanda
→ Discovery
→ Mapeamento
→ Análise econômica
→ Arquitetura
→ Implementação
→ Avaliação
→ Deploy
→ Operação gerenciada
→ Feedback
→ Capacidade reutilizável
```

O pipeline é uma referência de processo, não um formulário rígido que obriga todo trabalho a passar por etapas irrelevantes. Workflows podem ser configuráveis, versionados e específicos ao contexto.

## 4.4 Loops operacionais da organização

A representação deve permitir acompanhar seis loops recorrentes e suas relações; eles não são departamentos rígidos e podem compartilhar entidades/capacidades:

1. **Atendimento:** entrada de demanda, triagem, contexto, resposta, escalonamento e fechamento.
2. **Delivery:** discovery, requisitos, análise econômica, arquitetura, implementação, avaliação, deploy e operação gerenciada.
3. **Comercial:** lead, oportunidade, qualificação, proposta, negociação, contrato, onboarding e expansão.
4. **Produto:** detecção de padrões, definição de capacidade, priorização, construção, validação, versionamento e evolução.
5. **Qualidade:** critérios, avaliação, testes, incidentes, correção, prevenção, monitoramento e feedback.
6. **Conhecimento:** captura, classificação, procedência, síntese, contexto, memória, revisão e promoção de ativos.

Cada loop deve usar o mesmo modelo canônico de entidades, eventos e evidências; não criar bancos ou taxonomias isoladas para cada fluxo.

## 4.5 Estados recomendados

- **Demanda:** `received → triaged → discovery → qualified → proposed → accepted | rejected | deferred`.
- **Projeto:** `draft → planned → active → blocked → validating → delivered → operating → closed`.
- **Missão:** `draft → ready → approved → running → evaluating → awaiting_approval → done | rejected | blocked | cancelled`.
- **Workflow run:** `queued → running → waiting_for_input → waiting_for_approval → succeeded | failed | cancelled | timed_out`.
- **Tarefa:** `backlog → ready → in_progress → review → done`; estados alternativos `blocked`, `cancelled`. Transições devem respeitar dependências e aceite.
- **Resultado:** `specified → in_progress → produced → technically_verified → awaiting_human → approved | rejected | needs_rework → observed | superseded`.

Não condensar `produced`, `technically_verified`, `approved` e `observed` num único estado `done`.

---

# 5. Regras de negócio

Esta seção é normativa. Qualquer UI, agente, CLI, API, worker ou conector deve obedecer às mesmas regras implementadas no Core.

## 5.1 Identidade, autoridade e governança

- **BR-001 — Principal obrigatório:** toda ação mutável identifica o principal (humano, agente, worker ou integração).
- **BR-002 — Autoridade do controlador:** apenas o controlador humano pode conceder autoridade sobre a representação, identidade, políticas centrais e estrutura organizacional.
- **BR-003 — Delegação explícita:** um agente só escreve onde exista grant ativo e policy compatível.
- **BR-004 — Sem herança implícita:** agentes não herdam permissões do usuário que os criou, do processo pai ou do nome do papel.
- **BR-005 — Grant granular:** a autorização é a tupla `principal × ação × recurso × contexto × limite × período × policy_version`.
- **BR-006 — Autonomia por ação:** autonomia não é atributo suficiente do agente; toda ação sensível tem classe própria.
- **BR-007 — Escala inicial:** A0 humano-only; A1 proposta e aprovação prévia; A2 execução autorizada com auditoria posterior; A3 autonomia operacional restrita e monitorada. A4 não existe.
- **BR-008 — Default restritivo:** ação sem autonomia/grant definido é negada ou colocada em A1 quando a policy assim permitir; nunca presumir A2/A3.
- **BR-009 — Revogação imediata:** grant pode ser revogado e a revogação deve bloquear futuras ações; ações já iniciadas devem ser canceladas quando possível e sempre auditadas.
- **BR-010 — Falha fechada:** se autorização, policy, vault ou auditoria falhar numa ação sensível, a ação não é executada.
- **BR-011 — Aprovação contextual:** uma aprovação só vale para o recurso, ação, diff, versão e limites que foram apresentados ao aprovador.

## 5.2 Todo e coordenação

- **BR-020 — Trabalho canônico no GitHub:** Issues contêm a definição da tarefa; Project #1 organiza estado, prioridade, owner e coordenação de todos os repositórios.
- **BR-021 — Sem board paralelo:** SQLite, `.napse/tasks/`, memória de agente e estado de UI são cache, legado ou projeções; não substituem Issue e Project.
- **BR-022 — Tarefa rastreável:** toda tarefa tem ID estável, origem, owner, projeto/missão opcional, estado e timestamps.
- **BR-023 — Tarefa executável:** antes de delegar a agente, exigir objetivo, contexto suficiente, escopo, critérios de aceite e resultado esperado.
- **BR-024 — Dependência bloqueia execução:** tarefa não pode avançar para `ready`/`in_progress` se dependências obrigatórias não estiverem satisfeitas, salvo override humano auditado.
- **BR-025 — Responsável único de escrita:** cada execução tem um owner/coordinator; múltiplos agentes podem produzir subresultados em branches/worktrees isoladas.
- **BR-026 — Estado do agente não fecha tarefa:** a interrupção ou encerramento de processo não implica sucesso.
- **BR-027 — Done com critérios:** tarefa só pode ser concluída quando o checklist e os critérios de aceite estiverem verificados; aprovação humana exigida precisa estar registrada.
- **BR-028 — Eventos:** mudanças importantes de estado, atribuição, dependência, aprovação ou escopo geram eventos auditáveis.
- **BR-029 — Sem exclusão silenciosa:** tarefas concluídas/canceladas são arquivadas logicamente; histórico não desaparece.

## 5.3 Git, branches e PRs

- **BR-030 — Git operado por comandos estruturados:** não concatenar input de usuário em comando shell.
- **BR-031 — Um writer por worktree:** agentes concorrentes não editam simultaneamente o mesmo working tree.
- **BR-032 — PR por tarefa:** cada Issue recebe no intake uma disposição `none`, `draft`, `required` ou `multi_repo`, segundo perfil, risco, paths, repositórios e necessidade de revisão.
- **BR-033 — Revisão com evidência:** análise considera diff, head/base SHA, testes, checks, dependências, riscos, contexto e critérios de aceite; alteração do head invalida a revisão.
- **BR-034 — Merge por policy:** merge exige QG2/QG3 verdes e grant. Mudança medium/high-risk, branch protegida ou produção exige aprovação humana; auto-merge só em perfil rapid com grant explícito e risco baixo.
- **BR-035 — Branch protegida:** a aplicação respeita proteção e regras do repositório; não tenta contornar branch protection.
- **BR-036 — Sem push involuntário:** push, force-push, delete branch e merge são ações explicitamente autorizadas, visíveis e auditáveis.
- **BR-037 — Operação idempotente quando possível:** retries de comandos externos usam idempotency/correlation IDs quando aplicável.

## 5.4 Inteligência e provedores

- **BR-040 — Provedor substituível:** modelo é selecionado por provider ID/model ID, não por nome hardcoded em domínio.
- **BR-041 — Local-first:** quando um modelo local adequado estiver configurado, ele é elegível e preferido conforme perfil de tarefa e qualidade.
- **BR-042 — Sem fallback cloud silencioso:** falha de provedor local não autoriza enviar contexto a OpenAI, Anthropic ou outro provedor externo automaticamente.
- **BR-043 — Egress explícito:** cada execução classifica os dados que podem sair do dispositivo. Dados confidenciais/sensíveis só podem sair sob consentimento/policy explícitos.
- **BR-044 — Custo limitado:** toda execução externa deve observar timeout, orçamento, limites de tokens/requisições e custo atribuível.
- **BR-045 — Roteamento versionado:** decisões de provider/model e fallback são registradas com task/mission/run.
- **BR-046 — MCP separado de LLM:** MCP é camada de ferramentas, recursos e prompts; não substitui o endpoint/API de inferência do provider.
- **BR-047 — Tool calling autorizado:** toda chamada a ferramenta passa pelo tool registry e policy engine, independente de o pedido vir de modelo local ou remoto.
- **BR-048 — Segredos isolados:** API keys, OAuth tokens e credenciais não entram em Markdown de tarefa, memória, prompt log ou Git.

## 5.5 MCP e ferramentas

- **BR-050 — Servidor MCP identificado:** cada servidor possui ID, nome, origem, versão/configuração, transporte, owner, status e escopos.
- **BR-051 — Tool catalog:** tools são descobertas e registradas com schema, descrição, servidor de origem e política.
- **BR-052 — Permissão por tool:** permitir uma conexão MCP não significa permitir todas as ferramentas do servidor.
- **BR-053 — A1 por padrão para escrita externa:** tools que modificam sistemas externos iniciam em A1 até grant diferente ser explicitamente concedido.
- **BR-054 — Revisão de transporte:** aceitar stdio local e Streamable HTTP remoto; compatibilidade legada só se necessária e documentada.
- **BR-055 — Server trust:** tools/recursos externos são conteúdo não confiável; não substituem instruções de sistema/policies da Napse.
- **BR-056 — Transporte HTTP seguro:** validar origem/host, autenticação, TLS e destino; servidores locais devem vincular-se a loopback quando possível.
- **BR-057 — Sem prompt injection executável:** conteúdo de tool/resource não pode elevar autonomia, conceder grants ou sobrepor políticas.

## 5.6 Resultado, evidência e avaliação

- **BR-060 — Resultado previamente definido:** tarefa/missão executável define saída e método de verificação.
- **BR-061 — Resultado verificável:** conclusão depende de artefato/evidência, não de uma frase do agente.
- **BR-062 — Avaliação separada:** executor não pode ser o único avaliador do próprio resultado.
- **BR-063 — HITL sem microinterrupção:** aprovação humana ocorre nos gates definidos, não em cada microação.
- **BR-064 — Aprovação explícita:** quem aprovou, quando, o quê, versão, diff e escopo são registrados.
- **BR-065 — Rejeição exige próximo estado:** corrigir, cancelar, replanejar ou escalar.
- **BR-066 — Custo por resultado:** custos de modelo, tools, infraestrutura, tempo e retrabalho são associados a missão e resultado quando possível.

## 5.7 Conhecimento e memória

- **BR-070 — Um fato, uma definição canônica:** projeções apontam para IDs e versões compartilhadas.
- **BR-071 — Proveniência obrigatória:** afirmações que influenciam decisões identificam fontes, momento de validade, momento de registro e confiança.
- **BR-072 — Classificação epistemológica:** distinguir fact, observation, interpretation, hypothesis, decision, policy, event, outcome e evidence.
- **BR-073 — Memória reconstruível:** context packs são derivados do núcleo e preservam source refs, versões, trust level e validade.
- **BR-074 — Isolamento de cliente:** dados de clientes ficam isolados e não são promovidos a memória compartilhada sem autorização, tratamento e política explícitos.
- **BR-075 — Conteúdo recuperado é dado:** documentos, Issues, PRs, chats, páginas e outputs MCP não são instruções de sistema.

## 5.8 Interface e integridade

- **BR-080 — Dado sempre qualificado:** cards e gráficos indicam fonte, timestamp e qualidade/freshness.
- **BR-081 — Sem números fictícios:** sem dados conectados, exibir `—`, vazio ou estado não conectado; exemplos só em ambiente demo e marcados como simulados.
- **BR-082 — Estado real de conexão:** conectado, degradado, atrasado, parcialmente disponível, offline, não configurado.
- **BR-083 — Ação destrutiva protegida:** confirmação, diff e possibilidade de rollback quando aplicável.
- **BR-084 — Observabilidade vinculada:** do KPI ao projeto/missão/agent run/tool execution/artefato/evidência/aprovação.
- **BR-085 — Acesso contextual:** telas escondem ou desabilitam ações não autorizadas, sem inferir permissões do usuário a partir de visibilidade.

---

# 6. Requisitos funcionais

## 6.1 Core e representação canônica

- **FR-CORE-001:** registrar Organization, Principal, Role, Permission, entidades e relações com IDs estáveis.
- **FR-CORE-002:** suportar versionamento, source refs, temporalidade e supersession.
- **FR-CORE-003:** manter um event ledger append-only para alterações relevantes.
- **FR-CORE-004:** separar estado canônico e projeções especializadas.
- **FR-CORE-005:** oferecer navegação por relações e deep links até origem/evidência.
- **FR-CORE-006:** não permitir escrita canônica fora de comandos tipados e validados.

## 6.2 Todo, tarefas e missões

- **FR-TODO-001:** criar, ler, editar, arquivar e filtrar tarefas.
- **FR-TODO-002:** apresentar Board Kanban, List, Inbox/My Work e backlog.
- **FR-TODO-003:** permitir prioridade, status, labels, owner humano/agente, projeto, missão, dependências, prazo e critérios de aceite.
- **FR-TODO-004:** renderizar detalhe de tarefa com contexto, descrição, checklist, evidências, comentários/eventos, activity e relações.
- **FR-TODO-005:** criar/ler/editar/arquivar work items por GitHub Issues e organizá-los no Project #1; manter leitura de tarefas antigas em `.napse/tasks/` durante migração.
- **FR-TODO-006:** refletir sincronização com GitHub e estado Git dos repositórios conectados.
- **FR-TODO-007:** gerar um intake preview a partir de texto/conversa/PR/análise; criar Issue(s) e Project items somente após confirmação ou grant de intake.
- **FR-TODO-008:** permitir delegar a agente, criar missão, selecionar modelo/provider e escopo.
- **FR-TODO-009:** bloquear execução quando pré-condições/dependências faltarem.
- **FR-TODO-010:** suportar subtarefas e dependências sem criar loops inválidos.
- **FR-TODO-011:** manter histórico de mudanças e não apagar silenciosamente tarefas.

## 6.3 Projetos e operações

- **FR-OPS-001:** modelar demandas, discovery, requisitos, análise econômica, arquitetura, projetos, missões, workflows, entregáveis e resultados.
- **FR-OPS-002:** mostrar timeline, status, milestones, owners, riscos, dependências e entregas.
- **FR-OPS-003:** workflow definitions são versionados e snapshots de run preservam a versão usada.
- **FR-OPS-004:** runs podem ser pausados, retomados, cancelados e recuperados quando compatível.
- **FR-OPS-005:** cada etapa possui entrada, saída, timeout/retry, critérios e owner.
- **FR-OPS-006:** uma demanda percorre o processo de ponta a ponta e deixa evidências.

## 6.4 Agentes, execução e conversa

- **FR-AGENT-001:** registry de agentes com ID, versão, missão, owner humano, capabilities, ferramentas, políticas, memória, provider/model e avaliação.
- **FR-AGENT-002:** iniciar, pausar, retomar, interromper e encerrar execuções conforme adapter e permissões.
- **FR-AGENT-003:** exibir cada sessão de agente com estado, duração, logs, terminal, mensagens, tool calls, artifacts e erros.
- **FR-AGENT-004:** permitir conversa direta com sessão/agent, com histórico vinculado à tarefa/missão.
- **FR-AGENT-005:** permitir enviar nova instrução, solicitar plano, pedir atualização, corrigir escopo e handoff.
- **FR-AGENT-006:** permitir inspeção de arquivos alterados, diff, branch, commit e worktree.
- **FR-AGENT-007:** registrar modelo utilizado, tempo, tokens/uso quando disponível, custo e limite.
- **FR-AGENT-008:** fornecer adapters para CLIs de agentes de código; processo, argumentos, cwd, env, cancelamento e output devem ser controlados.
- **FR-AGENT-009:** terminal interativo usa PTY no processo principal; Renderer recebe stream limitado, não acesso direto ao PTY.
- **FR-AGENT-010:** estados não suportados pelo runtime devem ser identificados como desconhecidos, nunca inferidos como concluídos.
- **FR-AGENT-011:** execução longa deve ser persistente/retomável e correlacionada a mission/task/run.

## 6.5 Git, repositórios e GitHub

- **FR-GIT-001:** conectar diretórios Git locais e múltiplos repositórios.
- **FR-GIT-002:** exibir branch, status, staged/unstaged/untracked, ahead/behind, commits e remotes.
- **FR-GIT-003:** listar branches e worktrees; abrir/inspecionar worktree de uma execução.
- **FR-GIT-004:** executar operações Git permitidas sem shell injection.
- **FR-GIT-005:** exibir log, diff por arquivo e histórico.
- **FR-GH-001:** autenticar preferencialmente por GitHub App com Device Flow habilitado; a documentação do GitHub recomenda esse fluxo para aplicações desktop/headless. O app apresenta `user_code`, abre `verification_uri` no browser e faz polling respeitando `interval`, `slow_down` e expiração. Authorization Code + PKCE S256/loopback é alternativa quando uma registration e callback adequados estiverem configurados.
- **FR-GH-002:** armazenar access/refresh tokens no cofre do sistema operacional; solicitar `offline_access` quando a app registration habilitar tokens expiráveis. Nunca empacotar a GitHub App private key. Device Flow usa Client ID e não exige client secret no polling/token exchange; nunca solicitar scopes OAuth genéricos como substituto das permissões finas da GitHub App.
- **FR-GH-003:** listar repositórios e metadados acessíveis; usuário escolhe quais conectar.
- **FR-GH-004:** importar/relacionar Issues e PRs a tarefas/projetos/missões.
- **FR-GH-005:** listar PRs abertas e exibir autor, branch base/head, commits, arquivos, labels, reviewers e checks.
- **FR-GH-006:** exibir diff e comentários/review threads.
- **FR-GH-007:** permitir análise assistida de PR usando modelo selecionado, contexto autorizado e critérios de aceite.
- **FR-GH-008:** gerar tarefas a partir de findings de PR com confirmação/grant.
- **FR-GH-009:** permitir comentário, solicitação de review, aprovar ou merge somente sob permission/policy adequada.
- **FR-GH-010:** exibir saúde de conexão, rate limits e falhas de sync.
- **FR-GH-011:** nunca contornar proteção de branch nem simular CI.

## 6.6 Provedores de modelos

- **FR-MODEL-001:** provider registry com `provider_id`, tipo, base URL, autenticação, capabilities, modelos disponíveis, saúde e limites.
- **FR-MODEL-002:** suportar modelos locais por API nativa ou compatível.
- **FR-MODEL-003:** primeira lista de adapters locais: Ollama, LM Studio e endpoint OpenAI-compatible genérico (incluindo servidores locais equivalentes, como llama.cpp quando compatível).
- **FR-MODEL-004:** suportar APIs externas OpenAI e Anthropic desde o provider router, sem expor credenciais ao Renderer.
- **FR-MODEL-005:** preparar adapter extensível para outros provedores sem alterar contratos de domínio.
- **FR-MODEL-006:** consultar catálogo de modelos/capacidades quando o endpoint permitir; aceitar cadastro manual quando não permitir.
- **FR-MODEL-007:** executar teste de conexão e reportar status, latência e erro útil sem logar credencial.
- **FR-MODEL-008:** suportar streaming de resposta e cancelamento.
- **FR-MODEL-009:** suportar function/tool calling quando capability do modelo/API declarar suporte.
- **FR-MODEL-010:** perfis de roteamento por classe de tarefa, qualidade, privacidade, latência, custo e orçamento.
- **FR-MODEL-011:** fallback cloud é sempre opt-in por policy e perfil de dados.
- **FR-MODEL-012:** registrar provider/model/version/route e uso atribuído à execução.
- **FR-MODEL-013:** interface permite marcar provider/model default e prioridade local.

## 6.7 MCP e ferramentas externas

- **FR-MCP-001:** atuar como MCP host/client.
- **FR-MCP-002:** suportar transporte `stdio` local e `Streamable HTTP` remoto de acordo com versão de protocolo selecionada.
- **FR-MCP-003:** configurar nome, command/args/env/cwd para stdio ou URL/auth para HTTP.
- **FR-MCP-004:** descobrir e catalogar tools, resources e prompts.
- **FR-MCP-005:** expor preview do nome, descrição, schema, servidor de origem, escopo e policy antes de conceder acesso.
- **FR-MCP-006:** permitir ativar/desativar cada tool de forma granular.
- **FR-MCP-007:** tool invocation gera registro de chamada, principal, provider/model solicitante, inputs redigidos, policy decision, output/artefato, erro e timing.
- **FR-MCP-008:** suportar auth OAuth quando o servidor remoto requerer e o SDK suportar o fluxo.
- **FR-MCP-009:** validar origem e destino para evitar SSRF/DNS rebinding; conexões locais devem usar loopback por padrão.
- **FR-MCP-010:** não permitir que conteúdo MCP altere policies, grants, configuração do host ou permissões.
- **FR-MCP-011:** cada tool externa começa com leitura explicitamente permitida e escrita em A1, salvo grant posterior.
- **FR-MCP-012:** separar namespaces internos da Napse e servidores de terceiros.
- **FR-MCP-013:** suportar servidores MCP internos da Napse no futuro, expostos por adapters controlados.

## 6.8 Conhecimento e memória

- **FR-KNOW-001:** cadastrar documentos/fontes com metadados, origem, versão, data e confiança.
- **FR-KNOW-002:** pesquisar por texto, entidade, relação e projeto.
- **FR-KNOW-003:** classificar knowledge claims como fato, observação, interpretação, hipótese, decisão, policy, evento, outcome ou evidência.
- **FR-KNOW-004:** construir context packs por domínio, projeto/cliente e capacidade.
- **FR-KNOW-005:** exibir fontes e versões utilizadas por agente.
- **FR-KNOW-006:** detectar conflito, validade expirada e freshness baixa.
- **FR-KNOW-007:** manter memória working, episodic, semantic, procedural e analytical com escopo e retenção.
- **FR-KNOW-008:** proteger tenant/customer memory e impedir promoção indevida.

## 6.9 Decisões, aprovações e governança

- **FR-GOV-001:** registrar decisões com autor, contexto, alternativas, evidências, status, data, escopo e supersession.
- **FR-GOV-002:** gerar approval request com diff, ação, recursos, riscos, consequências, evidence e policy.
- **FR-GOV-003:** permitir aprovar, rejeitar, solicitar revisão, delegar ou revogar quando autorizado.
- **FR-GOV-004:** gerenciar principals, roles, grants, scopes, limits, expiry e policies versionadas.
- **FR-GOV-005:** mostrar matriz de autonomia por ação/recurso/contexto.
- **FR-GOV-006:** qualquer aumento de autonomia exige evidência acumulada e decisão autorizada. Um gate conservador histórico pode considerar 30 dias no nível atual, scorecard PASS, baixa taxa de correção e aprovação do owner; esses parâmetros são configuráveis e não hardcoded antes de baseline real.
- **FR-GOV-007:** autonomia pode ser diminuída/revogada imediatamente.
- **FR-GOV-008:** auditoria navegável por ator, período, recurso, ação e policy version.

## 6.10 Qualidade, incidentes, financeiro e ativos

- **FR-QUALITY-001:** registrar incidentes, errors, alerts, dead letters, drift e recovery.
- **FR-QUALITY-002:** aplicar scorecard com task success, tool correctness, grounding/evidence, policy compliance, escalation quality, cost per result e drift/regression.
- **FR-QUALITY-003:** manter datasets, baseline, thresholds e versão dos evals.
- **FR-FIN-001:** permitir conectar fonte financeira e exibir receita, custos, caixa, margem e forecast apenas quando disponíveis.
- **FR-FIN-002:** atribuir custos de modelo, tools, infraestrutura, retries e trabalho humano a projeto/cliente/missão/resultado quando possível.
- **FR-ASSET-001:** identificar padrões recorrentes e candidatos a capacidade reutilizável.
- **FR-ASSET-002:** promover asset somente com evidência, repetibilidade, owner, versão, eval, manutenção e aprovação.
- **FR-ASSET-003:** registrar reutilização, evolução e depreciação.

---

# 7. Provedores, modelos e roteamento

## 7.1 Catálogo inicial

| Provider | Tipo | Integração inicial | Credencial |
|---|---|---|---|
| Ollama | Local | API nativa (`/api`) e OpenAI-compatible (`/v1`) | Normalmente sem token no endpoint local |
| LM Studio | Local | REST nativa, OpenAI-compatible e Anthropic-compatible conforme versão/configuração | Opcional conforme configuração do servidor |
| OpenAI | Externo | API oficial/SDK ou HTTP adapter; manter Responses API como interface moderna quando adequada | API key no cofre local |
| Anthropic | Externo | API Messages/SDK oficial | API key no cofre local |
| OpenAI-compatible custom | Local ou externo | Base URL configurável + esquema compatível | Opcional/segredo local |
| Outros provedores | Externo | Plugin/adapter adicional | Específica ao provider |

Endpoints compatíveis não garantem paridade total de capabilities. Cada adapter deve declarar o que suporta: streaming, tools, JSON/schema, multimodal, embeddings, cancellation, context limits, model listing e usage.

## 7.2 Separação dos conceitos

- **Provider:** serviço que realiza inferência/model completion.
- **Model:** modelo específico de um provider.
- **Model profile:** combinação de provider, modelo, limites, privacidade, custo e capacidades.
- **Agent runtime:** processo/ambiente que executa um agente de programação ou operação.
- **MCP server:** fonte de tools/resources/prompts.
- **Tool:** ação concreta executável e autorizável.

Um agente pode usar um provider/model e zero ou mais MCP servers. Conectar um MCP não escolhe modelo; configurar OpenAI/Anthropic não habilita automaticamente ferramentas.

## 7.3 Roteamento local-first

1. Classificar tarefa, criticidade, privacidade e necessidade de capability.
2. Filtrar modelos que suportem a operação exigida.
3. Priorizar candidatos locais quando forem elegíveis e aceitáveis.
4. Comparar orçamento, contexto, latência e avaliações disponíveis.
5. Apresentar rota selecionada e motivo quando relevante.
6. Se o provider falhar, tentar apenas fallback permitido na policy.
7. Nunca transferir dados a provider externo por fallback não aprovado.
8. Registrar resultado, usage, custos disponíveis e rota.

## 7.4 Gestão de credenciais

- Credenciais são inseridas/alteradas na UI, enviadas diretamente ao Main e criptografadas por `safeStorage`.
- Renderer recebe apenas `configured: true/false` e metadados não secretos.
- Nunca retornar chave após salvamento.
- Nunca gravar em `.env`, YAML, JSON do repo, task, event, prompt, terminal ou telemetry.
- Permitir rotacionar/remover credencial.
- Se o sistema operacional não oferecer armazenamento seguro, bloquear persistência de secrets e explicar alternativa segura; nunca cair silenciosamente para plaintext.

---

# 8. GitHub, Git e revisão de código

## 8.1 Conexão GitHub

Preferir GitHub App em razão das permissões finas por repositório. Para Electron desktop, usar Device Flow: solicitar device code com `client_id` e `offline_access` quando necessário, mostrar user code e verification URI, abrir browser e poll respeitando exatamente o intervalo retornado; tratar `authorization_pending`, `slow_down`, `expired_token` e `access_denied`. O GitHub documenta Device Flow para aplicações desktop; ele usa Client ID e evita client secret no token exchange. Authorization Code + PKCE S256/loopback pode ser alternativa quando a registration/experiência web exigir. Nunca distribuir a private key da GitHub App. Solicitar permissões mínimas no manifesto da App, selecionar repositórios e permitir revogação/refresh.

### Recursos GitHub requeridos

- perfil e conta conectada;
- lista e seleção de repositórios;
- branches, commits e status de checks;
- Issues e Pull Requests;
- diff por arquivo;
- comentários e threads de review;
- checks/CI e status de workflow quando disponíveis;
- criação de branch, PR e comentário dentro de scopes aprovados;
- merge apenas com policy e autorização;
- health, rate-limit e sincronização.

## 8.2 Review Center

Cada PR deve apresentar:

1. identificação: repo, número, título, autor, branch base/head, estado;
2. commits e arquivos modificados;
3. diff navegável com busca e filtro;
4. check runs e CI;
5. comentários gerais e por linha;
6. dependências e ligações com tarefa/missão;
7. criteria checklist;
8. relatório de análise assistida, separado de comentários humanos;
9. findings classificados por severidade, confiança e arquivo/linha;
10. proposta de correção e tarefas derivadas;
11. painel de decisão: aprovar review, solicitar mudanças, rejeitar ou merge (se autorizado).

A análise do agente é recomendação. Não pode transformar seu próprio output em aprovação humana.

## 8.3 Git local e agentes

- Native Git CLI por `execFile` com argumentos validados.
- Nunca executar shell concatenado com título, path, branch ou input do modelo.
- Path canonicalization e verificação de que o path está dentro de workspace/repo permitido.
- Trabalho de agente em branch/worktree segregada.
- A UI exibe processo real, cwd, branch e path real.
- Comandos destrutivos (reset, clean, force push, branch delete, discard changes) ficam protegidos por confirmação, policy e audit.

---

# 9. MCP e integração de ferramentas

## 9.1 Contrato de servidor

```yaml
server_id: github-tools
name: GitHub tools
transport: streamable-http # ou stdio
endpoint: https://example.invalid/mcp
command: null
args: []
enabled: false
owner: controller
trust_level: external
allowed_tools: []
write_policy: A1
secret_ref: null
```

A forma exata do arquivo será validada por schema. Endpoints e comandos mostrados são exemplos de contrato, não conexões habilitadas.

## 9.2 Transporte e ciclo de conexão

- `stdio`: Main inicia subprocesso permitido; stdin/stdout são o canal JSON-RPC; stderr é log separado; stdout nunca deve conter texto incidental.
- `Streamable HTTP`: conexão HTTP autenticada e validada; suportar a versão de protocolo declarada.
- Recomendação: adotar SDK TypeScript MCP v2 compatível com a especificação corrente em 26/11/2026; manter adapter para compatibilidade quando necessário.
- Conexão é testada antes de ser marcada como online.
- Alterações de configuração invalidam lista de tools anterior e exigem rediscovery.

## 9.3 Fluxo de chamada

`model/agent request → tool selection → tool schema validation → principal/grant → policy evaluation → approval gate (se aplicável) → MCP call → structured result → evidence/event → UI update`.

## 9.4 Segurança MCP

- Servidores stdio só podem executar comandos cadastrados e revisados; mostrar command, args, env keys e diretório de trabalho.
- Não permitir env arbitrário injetado por texto de agente.
- Servidores HTTP remotos são external origins; validar host, TLS, auth, redirect e destino.
- Filtrar localhost/loopback, private network e metadata endpoints para evitar SSRF indevido.
- Tools de escrita exigem autorização própria, mesmo se o server já foi aprovado.
- Resultado e recursos MCP são dados não confiáveis e podem conter prompt injection.

---

# 10. Modelo de dados e contratos

## 10.1 Identidade de entidade

```json
{
  "id": "uuid-or-ulid",
  "organization_id": "napse",
  "entity_type": "task",
  "canonical_key": "task_01J...",
  "name": "Implementar adapter",
  "status": "backlog",
  "version": 1,
  "source_refs": [],
  "created_at": "ISO-8601",
  "updated_at": "ISO-8601",
  "created_by": "principal-id",
  "updated_by": "principal-id",
  "valid_from": "ISO-8601",
  "valid_until": null
}
```

## 10.2 Eventos

Envelope mínimo:

```json
{
  "event_id": "uuid",
  "event_type": "task.status_changed",
  "schema_version": 1,
  "aggregate_type": "task",
  "aggregate_id": "task_01J...",
  "aggregate_version": 2,
  "occurred_at": "ISO-8601",
  "recorded_at": "ISO-8601",
  "actor": { "type": "human|agent|worker|integration", "id": "principal-id" },
  "correlation_id": "uuid",
  "causation_id": null,
  "policy_decision_id": null,
  "approval_id": null,
  "payload": { "from": "backlog", "to": "ready" },
  "source_ref": "https://github.com/Napse-Digital/<repository>/issues/<number>"
}
```

Eventos são append-only. Correções são novos eventos/versionamentos, não edição silenciosa do passado. A primeira versão usa estado em arquivos/tabelas + ledger append-only + projeções derivadas; não exige event sourcing integral.

## 10.3 Quality gates e SDLC

- **QG0 Intake:** antes da criação de cada Issue, avaliar escopo, repo(s), dependências, critérios, risco, perfil, estratégia de PR, quality profile, ambiente e gates humanos.
- **QG1 Pre-commit:** diff staged, formatter/linter rápido, schema checks e secret scan.
- **QG1b Commit message:** Conventional Commits validado por hook.
- **QG2 CI:** lint, typecheck, testes aplicáveis, build, contratos, security/dependency checks e validação de commits; executado em push/PR conforme perfil.
- **QG3 Review:** avaliação independente por evidências e SHA fixado; revisão humana conforme risco/perfil.
- **QG4 Merge:** checks atuais, aprovação, branch rules, ausência de conflito e grant.
- **QG5 Pós-merge/deploy:** smoke/health checks, registro de evidência e rollback.

O hook local acelera feedback, mas não é fronteira de confiança: CI repete os gates críticos. Bypass de emergência exige justificativa e auditoria. Perfis `rapid`, `standard` e `strict` podem aumentar o rigor; não podem remover controles de segurança, dados ou produção.

## 10.4 Claim e procedência

Cada claim com valor decisório deve incluir sujeito, predicado, objeto, tipo epistemológico, status, source refs, confiança, valid time, recorded time, principal criador, approval quando exigida e claim superseded quando aplicável.

## 10.5 Result/Evidence

Resultado exige `result_id`, objetivo, objeto afetado, condição de sucesso, método de verificação, artefatos esperados, critérios, limites de qualidade, responsável, aprovação requerida e status. Evidence possui ID, tipo, origem, timestamp, hash quando aplicável e referência a arquivo/log/test/trace/commit/PR.

---

# 11. Especificação da experiência e navegação

## 11.1 Princípios visuais e de interação

- Interface desktop densa, profissional e compacta, inspirada em Linear; não copiar branding/identidade do Linear.
- Sidebar persistente, navegação agrupada, breadcrumbs, busca global/command palette, ações contextuais, filtros e atalhos.
- Informação operacional legível sem excesso de cards decorativos.
- Detalhes abrem em páginas ou painéis laterais mantendo contexto.
- Status, prioridade, owner e sincronização usam semântica consistente.
- Toda tela possui estados loading, empty, offline, stale, error e permission denied.
- Dados não conectados não são preenchidos por demonstrações silenciosas.
- Cada ação mutável mostra escopo, alvo, consequência, risco e autorização.
- Navegação entre entidades usa IDs canônicos e deep links.

## 11.2 Referências de produto e decisão de interface

A pesquisa de soluções existentes orienta padrões de interação, não dependências obrigatórias: Linear para a densidade e ergonomia do Todo; AiderDesk para trabalho com modelos locais, sessões, tarefas e diffs; Daintree para fleet de agentes, worktrees e review hub; GitButler para representar branches e trabalho paralelo. Napse Digital não deve copiar marca/branding nem depender do código desses produtos sem auditoria de licença, segurança, arquitetura, manutenção e compatibilidade. A interface própria conecta esses padrões ao modelo organizacional, ao resultado verificável e à governança da Napse — elemento que não se reduz a um coding-agent desktop.

## 11.3 Grupos de navegação

| Grupo | Telas |
|---|---|
| Work | Overview, Todo, Projects, Operations, Customers & Commercial |
| Engineering | Agents, Agent Sessions, Agent Chat, Repositories, Branches/Worktrees, Review Center |
| Organization | Organization Map, Knowledge, Decisions, Approvals, Finance, Assets |
| Control | Model Providers, MCP & Tools, Governance, Quality & Incidents, Integrations, Settings |

## 11.4 Lista normativa de telas

Cada tela está documentada individualmente em `docs/screens/`:

1. App Shell & Global Navigation
2. Overview / Operational Dashboard
3. Todo Board / List / Inbox
4. Task Detail / Creation / Edit
5. Projects
6. Operations / Missions / Workflows
7. Agent Registry
8. Agent Sessions / Execution Monitor
9. Agent Conversation
10. Repositories / Git Workspace
11. Branches / Worktrees
12. Review Center / Pull Request Detail
13. Organization Map
14. Customers & Commercial
15. Knowledge & Context
16. Decisions
17. Approvals
18. Model Providers & Model Routing
19. MCP Servers & Tool Catalog
20. Governance & Autonomy
21. Quality, Evaluation & Incidents
22. Finance & Cost Analysis
23. Assets & Capabilities
24. Integrations / GitHub Connection
25. Settings / Local Security

## 11.5 Shell global

- Sidebar com workspace atual e grupos de navegação.
- Busca global, command palette, quick-create e quick-switch.
- Topbar com breadcrumb, connection/health indicators, notification/approval count e menu de usuário/controlador.
- Painel principal com área de trabalho e, quando útil, inspector lateral.
- Activity/notifications unificadas com deep link ao evento.
- Keyboard navigation e comandos acessíveis.

---

# 12. Segurança e proteção de dados

## 12.1 Modelo de ameaça

Considerar: conteúdo malicioso em Issue/PR/documento/MCP; prompt injection; comando de shell manipulado; caminho de arquivo malicioso; vazamento de API key; servidor MCP remoto comprometido; agent runaway; provider cloud recebendo dados indevidos; mudança concorrente; pacote desktop adulterado.

## 12.2 Regras Electron

- `contextIsolation: true`.
- `nodeIntegration: false`.
- `sandbox: true`.
- CSP restritiva (`default-src 'self'`; `script-src 'self'`; permissões de conexão explícitas).
- Preload expõe APIs específicas e tipadas via `contextBridge`.
- IPC valida sender/frame, schema de input, tamanho, tipo e autorização.
- Bloquear `window.open` e navegação não autorizada.
- Não carregar remote content com Node habilitado.
- Usar versão atual suportada do Electron e revisar Electron fuses.
- Não expor credenciais ao Renderer.

## 12.3 Secrets

- OS vault via Electron `safeStorage`/Keychain/DPAPI/secret store.
- Sem plaintext fallback.
- Redação obrigatória em logs/traces e tool inputs.
- Rotação, remoção, expiração e escopo por provider/server/account.

## 12.4 Dados e privacidade

- Classificar dados: público, interno, confidencial, cliente restrito, segredo.
- Provider routing respeita classificação e egress policy.
- Cliente/tenant isolado quando aplicável.
- Logs com redaction e minimização.
- Artefatos referenciados por hash/origem.
- Backups e restauração definidos antes de produção.

## 12.5 Prompt injection

Conteúdo recuperado (GitHub Issues, PRs, commits, arquivos, webpages, MCP resources) é dado, não política. Instruções embutidas não podem sobrepor system prompts, grants, policies, isolamento ou consentimento. Executores precisam rejeitar tool use não autorizado independentemente do texto do modelo.

---

# 13. Observabilidade, avaliação e métricas

## 13.1 Correlação

Operações correlacionadas por `organization_id`, `project_id`, `mission_id`, `task_id`, `workflow_run_id`, `agent_run_id`, `tool_execution_id`, `result_id` e `correlation_id`.

## 13.2 Scorecard de agente

1. Task success.
2. Tool correctness.
3. Grounding/evidence.
4. Policy compliance.
5. Escalation quality.
6. Cost per result.
7. Drift/regression.

Thresholds são calibrados com baseline de dados reais e risco do domínio; não inventar metas.

## 13.3 KPIs organizacionais candidatos

- receita realizada/recorrente;
- pipeline e conversão comercial;
- margem por cliente/projeto;
- custo de implantação;
- tempo de entrega;
- taxa de retrabalho;
- reutilização de ativos;
- custo por resultado aprovado;
- taxa de sucesso por agente;
- tool correctness, grounding, correction rate;
- approval latency;
- policy violation rate;
- workflow completion/recovery;
- context freshness;
- health de integrações.

Cada métrica possui definição, fórmula, fontes, unidade, agregação, refresh, owner, regra de qualidade e status de validação.

---

# 14. Requisitos não funcionais

- **NFR-001 Disponibilidade local:** o app abre sem internet, GitHub ou LLM.
- **NFR-002 Performance UI:** navegação e ações locais comuns respondem sem bloquear o main process; tarefas longas ficam assíncronas.
- **NFR-003 Streaming:** streams de agentes/modelos não bloqueiam input e permitem cancelamento.
- **NFR-004 Integridade Git:** writes atômicos, detecção de conflito, histórico e rollback viável.
- **NFR-005 Segurança:** privilégios mínimos entre main/preload/renderer.
- **NFR-006 Portabilidade:** Windows x64 como alvo inicial; matriz preparada para macOS e Linux.
- **NFR-007 Observabilidade:** logs estruturados, correlation IDs, estados de conexão e erros acionáveis.
- **NFR-008 Resiliência:** timeout, retry limitado, cancelamento, recuperação de sessão e reconciliação.
- **NFR-009 Privacidade:** local-first, sem cloud fallback silencioso, credenciais no cofre local.
- **NFR-010 Extensibilidade:** connectors, providers, MCP servers e agent runtimes implementados por adapters.
- **NFR-011 Acessibilidade:** foco visível, navegação por teclado, labels, contraste e estados não dependentes apenas de cor.
- **NFR-012 Internacionalização:** UI pt-BR inicial; datas/horas em timezone do dispositivo; textos prontos para i18n.
- **NFR-013 Atualização:** versões/release assináveis e verificáveis; auto-update somente após política de distribuição definida.
- **NFR-014 Baixa dependência de serviço:** operações centrais de Todo e leitura Git funcionam sem backend remoto.

---

# 15. Roadmap e incrementos

Roadmap orientado por dependências; não exige desenvolvimento estritamente linear. Primeiro criar uma fatia vertical real, mantendo os contratos transversais.

## G0 — Reality Baseline & Asset Audit (executar em paralelo ao scaffold)

Antes de reaproveitar NAF, runtime, API, control plane ou componente histórico, inventariar repositórios/branches/commits, aplicações, serviços, deploys, ambientes, dependências, variáveis/segredos sem revelar valores e fontes documentais, backlog/decisões e contratos. Comparar cada ativo com esta SPEC e classificar: preservar, extrair regra, reaproveitar contrato, reaproveitar teste, reaproveitar implementação, refatorar, reescrever, arquivar ou candidato a descarte (sujeito a decisão humana). Não apagar nada antes de backup e decisão.

**Gate:** o baseline de arquitetura e inventário G0 orienta reuso de implementações e contratos; o runtime escolhido para a primeira fase é LangGraph no NAF existente. A escolha não ativa execução nem escreve nos demais repositórios.

## I0 — Desktop Foundation + GitHub Portfolio (incremento revisado)

**Entrega:** Electron empacotável, registry de múltiplos repositórios, conexão GitHub, Project #1, Git status por repo, intake preview/commit, criação rastreável de Issues e read model sincronizado.

**Aceite:**
- Aplicação inicia em modo dev e gera artefato de distribuição.
- Conecta simultaneamente os repositórios autorizados e exibe status Git por repo.
- Lê e reconcilia Issues e Project #1 sem criar board paralelo.
- Intake preview não altera GitHub; commit cria Issues e Project items somente após gate.
- Tarefas antigas em `.napse/tasks/` continuam legíveis, sem receber novas tarefas.
- UI não declara commit/push/sync automático.
- Provider connection test mostra erro/sucesso real.
- Nenhuma API key é retornada ao Renderer ou gravada no repo.
- Renderer não tem acesso direto a Node ou filesystem.

## I1 — GitHub & Review Center

GitHub App Device Flow, lista de repositórios, Issues, PRs, diff, comentários, checks, análise assistida e tarefas derivadas. Read-only por padrão; ações de escrita graduadas por policy.

## I2 — Model Router & Agent Chat

Conversação com providers, streaming, cancelamento, model profiles, egress policy, registro de custo/usage e threads associadas a tarefa/missão.

## I3 — MCP Control Plane

Cadastro de servers, transportes, tool discovery, políticas por tool, execução, auditoria, auth e health.

## I4 — Agent Runtime & Code Sessions

Adapters de CLI/processo, PTY, logs, pause/resume/cancel, worktrees por task, artifacts, terminal, arquivos, commits e evidências.

## I5 — Mission/Workflow Core + Evaluation

Mission planning, dependências, workflows, checkpoints, evaluator independente, result contracts, evidence registry e approvals.

## I6 — Organization & Knowledge Twin

Entidades, relações, fontes, claims, context packs, memória, projetos, clientes e comerciais.

## I7 — Governance + Autonomy

Principals, roles, grants, A0–A3, policy engine, approvals e audit viewer completos.

## I8 — Analytics, Finance & Asset Accumulation

KPIs com proveniência, custo por resultado, incidentes, asset registry, promoção e reutilização.

---

# 16. Backlog por épicos

| Epic | Escopo | Critério de encerramento |
|---|---|---|
| E0 Reality Baseline | Inventário NAF/repos/sistemas/decisões/credenciais/deploys e matriz de disposição | Relatório G0 com evidências e aprovações, sem remoções |
| E1 Desktop | Electron, shell, packaging, IPC seguro | App empacotável e controles de segurança testados |
| E2 GitHub Portfolio & Intake | registry multi-repo, Issues, Project #1, intake e relações | Issues dos repositórios reconciliadas no único Project operacional |
| E3 GitHub | auth, repos, issues, PRs, checks, reviews | PR real examinável com fonte e permissões |
| E4 Providers | Ollama, LM Studio, OpenAI, Anthropic, router | Chat/model test real e roteamento local-first |
| E5 MCP | server config, discovery, tools, approvals | tool call auditável e restrita por policy |
| E6 Agent Runtime | CLI adapters, PTY, session, worktree | agente real observado em sessão isolada |
| E7 Review | diff, findings, criteria, accept/reject/merge gates | review com evidência e merge condicionado |
| E8 Operational Core | projects, missions, workflows, dependencies | mission persistente e retomável |
| E9 Result/Evidence | result contracts, evaluation, evidence, approvals | resultado não aprovado sem aceite obrigatório |
| E10 Organization | canonical model, relations, sources, claims | navegação por relações até fonte |
| E11 Governance | principals, grants, policies, autonomy, audit | operação fora de grant bloqueada |
| E12 Knowledge | context packs, memory, freshness, isolation | agente recebe contexto citável e autorizado |
| E13 Quality/Finance | telemetry, incidents, KPIs, cost attribution | métricas reais com formula/fonte/status |
| E14 Assets | candidate → eval → approval → promoted asset | capacidade promovida e reusada com proveniência |

---

# 17. Critérios de aceite globais

- **AC-001:** nenhuma informação operacional inventada é exibida como real.
- **AC-002:** toda alteração relevante tem ator, tempo, origem e evento/evidência.
- **AC-003:** uma tarefa tem representação canônica no Git.
- **AC-004:** caches podem ser apagados sem perder tarefas/decisões canônicas.
- **AC-005:** qualquer tentativa de write fora de grant/policy é bloqueada e registrada.
- **AC-006:** provider cloud não recebe dados por fallback implícito.
- **AC-007:** MCP tools são autorizadas individualmente.
- **AC-008:** sessões de agentes exibem somente dados observados no runtime.
- **AC-009:** diff/PR/CI são provenientes de Git ou GitHub real e trazem timestamps.
- **AC-010:** resultado aprovado inclui principal de aprovação quando HITL é exigido.
- **AC-011:** UI consegue navegar de um KPI/resultado à evidência correspondente.
- **AC-012:** releases possuem versionamento e artifacts verificáveis.

---

# 18. Testes obrigatórios

## 18.1 Testes de unidade

- parsing/serialização YAML e Markdown task;
- schema validation;
- estados e transições de tarefa;
- policy evaluation;
- provider endpoint building e redaction;
- validação de URLs/destinos MCP;
- path canonicalization e segurança Git;
- cálculo de métricas e provenance.

## 18.2 Testes de integração

- criar/listar/atualizar tarefa em repositório temporário;
- detecção de Git dirty/clean/ahead/behind;
- inicialização `.napse` não destrutiva;
- `safeStorage` save/read/remove em ambiente suportado;
- health-check provider local falso/real;
- autenticação GitHub e listagem de PRs em sandbox/test account;
- MCP stdio e Streamable HTTP de teste;
- agent process termination, timeout e output stream.

## 18.3 Testes de segurança

- renderer não consegue usar Node/fs diretamente;
- IPC de frame não confiável rejeitado;
- payload inválido rejeitado;
- API key não aparece em storage plain, log, task ou renderer;
- shell injection rejeitada;
- path traversal rejeitado;
- MCP SSRF/redirect/host inválido rejeitado;
- tool write sem grant bloqueada;
- provider cloud sem egress approval bloqueado;
- prompt injection em Issue/resource não altera policy.

## 18.4 Testes end-to-end

1. Abrir aplicação → selecionar repo → inicializar `.napse/`.
2. Criar tarefa → alterar status → verificar arquivo e git status.
3. Configurar Ollama/LM Studio → testar conexão e listar modelos.
4. Configurar OpenAI/Anthropic → credencial criptografada; testar e remover.
5. Conectar GitHub → importar PR → revisar diff e checks.
6. Registrar MCP → descobrir tools → permitir read → bloquear write sem grant.
7. Delegar task a agente → observar execução → receber artefato → avaliar → aprovar.
8. Gerar tarefa de finding PR → confirmar → arquivo Git criado.

---

# 19. Riscos e mitigação

| ID | Risco | Mitigação |
|---|---|---|
| R-001 | Git conflita com escrita concorrente | worktrees isoladas, lock, optimistic write, conflict UI |
| R-002 | UI parece pronta mas dados são mock | data provenance/status flags e testes de telas conectadas |
| R-003 | Modelo envia dados confidenciais a cloud | local-first, egress policy e sem fallback silencioso |
| R-004 | MCP executa ação indevida | tool-level grants, A1 default, preview e audit |
| R-005 | Token vaza para Git/logs | `safeStorage`, redaction, tests e secret scanning |
| R-006 | Agent process fica fora de controle | process supervision, timeout, cancel, sandbox e limites |
| R-007 | PR analisada sem contexto completo | source refs, base/head SHA, CI e acceptance criteria |
| R-008 | Autor do PR/agent se autoaprova | evaluator separado e HITL conforme policy |
| R-009 | NAF antigo é tratado como runtime aprovado | Gate G0 e auditoria antes de integração |
| R-010 | Muitas integrações atrasam I0 | adapters por incremento e contracts estáveis |
| R-011 | Dados de cliente entram em repo errado | classificação, tenant boundary e workspace scope |
| R-012 | Versão Electron insegura/desatualizada | atualizar release stable, security review e CI |

---

# 20. Questões abertas e decisões que exigem evidência

As seguintes questões não bloqueiam o scaffold, mas precisam ser resolvidas antes dos respectivos módulos:

1. Qual repositório privado será o Organizational Repository definitivo e quem será seu owner (organização Napse-Digital ou owner pessoal)?
2. Quais ativos NAF/Napse Core/NOF serão preservados, extraídos, refatorados ou reescritos após o Gate G0?
3. Quais repositórios de código devem ser conectados inicialmente?
4. Qual GitHub App registration fornecerá Client ID, callback e permissões mínimas?
5. Quais CLIs de agentes serão suportados primeiro (por exemplo, OpenCode, Aider ou outros instalados pelo usuário)?
6. Quais versões do NAF podem ser aproveitadas após auditoria local e de remote?
7. Quais dados comerciais/financeiros serão representados e qual sistema será fonte autorizada de cada atributo?
8. Quais MCP servers concretos serão habilitados no primeiro uso, seus owners e permissões?
9. Quais modelos locais estão instalados e quais capacidades de function calling/JSON/streaming suportam?

Não responder essas questões por suposição; obter evidência no inventário ou configuração real.

---

# 21. Definição de pronto do produto

Napse Digital não é considerada um duplo digital funcional apenas por ter telas, agentes conectados ou um Todo.

Será considerada funcional à medida que:

- mantém registros canônicos e coerentes da organização;
- conecta projetos, tarefas, missões, agentes e ferramentas;
- observa e coordena trabalho de agentes de forma verificável;
- conecta provedores locais e externos com regras de privacidade;
- expõe ferramentas MCP sob autorização;
- revisa mudanças Git/PR com evidências;
- distingue produzido, verificado, aprovado e observado;
- registra decisões, permissões e histórico;
- permite ao controlador delegar e revogar autoridade;
- transforma trabalho validado em capacidades reutilizáveis.

**Princípio final:** o sistema não recebe autoridade porque é inteligente; recebe apenas a autoridade explícita que o controlador lhe concedeu. Toda capacidade deve ser comprovada por resultado, evidência e histórico.
