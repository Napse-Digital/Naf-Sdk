# NAPSE DIGITAL
## Master Implementation Blueprint — v0.1

**Documento:** NAPSE-DIGITAL-MASTER-IMPLEMENTATION-BLUEPRINT-v0.1.md  
**Data de elaboração:** 26 de novembro de 2026  
**Status:** especificação arquitetural inicial para reconciliação técnica e implementação  
**Objeto:** duplo digital integral da Napse  
**Natureza:** documento-mestre de arquitetura, contratos, dados, operação, inteligência, governança e construção

> **Tese de implementação:** construir uma representação computacional dinâmica da Napse que compartilhe um núcleo canônico de realidade organizacional e exponha contextos especializados para que sistemas de inteligência possam compreender, decidir e executar operações autorizadas. O sistema deve acumular capacidades reutilizáveis e demonstrar seu valor por resultados verificáveis, evidências e aprovação humana nos pontos definidos pela governança.

---

# Sumário

1. [Visão geral](#1-visão-geral)
2. [Contexto consolidado e reconciliação](#2-contexto-consolidado-e-reconciliação)
3. [Estado técnico conhecido](#3-estado-técnico-conhecido)
4. [Arquitetura geral](#4-arquitetura-geral)
5. [Core Architecture](#5-core-architecture)
6. [Organizational Data Model](#6-organizational-data-model)
7. [Context, Memory & Event Architecture](#7-context-memory--event-architecture)
8. [Operational Architecture](#8-operational-architecture)
9. [Intelligence & Agent Architecture](#9-intelligence--agent-architecture)
10. [Decision & Autonomy Architecture](#10-decision--autonomy-architecture)
11. [Results, Evidence & Human Approval](#11-results-evidence--human-approval)
12. [Integration Architecture](#12-integration-architecture)
13. [Operational Dashboard & Control Plane](#13-operational-dashboard--control-plane)
14. [Observability & Evaluation](#14-observability--evaluation)
15. [Security & Governance](#15-security--governance)
16. [Technology Stack & Infrastructure](#16-technology-stack--infrastructure)
17. [Learning & Organizational Capability Accumulation](#17-learning--organizational-capability-accumulation)
18. [Implementation Roadmap](#18-implementation-roadmap)
19. [Implementation Backlog](#19-implementation-backlog)
20. [Decision Register, Risks & Open Issues](#20-decision-register-risks--open-issues)
21. [Critérios de sucesso](#21-critério de sucesso)
22. [Glossário](#22-glossário)
23. [Fontes e limites da recuperação](#23-fontes-e-limites-da-recuperação)

---

# Convenções do documento

## 1.1. Classificação das afirmações

Para evitar que uma intenção seja confundida com uma funcionalidade entregue, cada afirmação arquitetural deve ser interpretada segundo esta classificação:

| Marca | Classificação | Significado |
|---|---|---|
| **[C]** | Confirmado | Decisão explicitamente estabelecida nas conversas mais recentes ou princípio reiterado pelo fundador. |
| **[H]** | Histórico | Definição ou estado registrado em documento/código anterior, com data identificável; pode ter sido substituído. |
| **[P]** | Proposta | Decisão técnica derivada para viabilizar a arquitetura; precisa ser validada contra ativos e restrições reais. |
| **[U]** | Não verificado | Informação cujo estado atual não foi comprovado nas fontes acessíveis. |

A classificação é aplicada especialmente a stack, estado de implementação, estratégia comercial e nomenclatura de componentes.

## 1.2. Princípios de fidelidade

- O documento não presume que uma funcionalidade existe porque aparece em um PRD, protótipo, tela ou backlog.
- Um teste descrito como planejado não é um teste executado.
- Uma interface ligada a mocks não é um control plane conectado à realidade.
- Uma decisão histórica não continua vigente apenas por permanecer no Notion.
- A autoridade de controle pertence ao controlador humano do sistema; permissões de escrita podem ser delegadas explicitamente.
- A autonomia deve ser concedida por ação, recurso, contexto e limite, nunca apenas pelo rótulo do agente.
- A unidade de avaliação da inteligência é o resultado verificável. Isso não significa que o resultado seja a unidade mínima do modelo de dados.
- O painel operacional é uma projeção da realidade representada. Não deve se tornar uma segunda fonte de verdade.

---

# 1. Visão geral

## 1.1. O que é a Napse Digital

A Napse Digital é o duplo digital da Napse: uma representação computacional da organização, da sua estrutura, das suas operações, dos seus recursos, do seu conhecimento, dos seus projetos, das suas relações econômicas e das suas capacidades.

O duplo digital não é:

- apenas um chatbot com documentos empresariais;
- apenas um sistema de gestão ou CRM;
- apenas um dashboard com indicadores;
- apenas uma automação de processos;
- apenas um conjunto de agentes especializados;
- apenas uma cópia do Notion, Linear, Git ou de outros sistemas de registro.

É a estrutura que conecta esses elementos, interpreta seus estados e permite que inteligências computacionais atuem sobre a realidade organizacional dentro de limites autorizados.

## 1.2. Objetivo organizacional

A Napse Digital deve absorver progressivamente trabalho intelectual e operacional que hoje depende de execução humana repetitiva ou de coordenação manual. O objetivo não é remover os fundadores da governança, mas reduzir sua necessidade de operar cada atividade.

A organização digital deve conseguir:

1. acompanhar continuamente o estado da empresa;
2. detectar mudanças, lacunas, problemas e oportunidades;
3. recuperar contexto relevante sem reconstrução manual;
4. decompor objetivos em missões e resultados esperados;
5. coordenar inteligências especializadas;
6. executar operações permitidas;
7. verificar artefatos, processos e resultados;
8. solicitar aprovação humana nos pontos definidos;
9. registrar decisões, evidências e alterações;
10. transformar experiências recorrentes em capacidades e ativos reutilizáveis.

## 1.3. Definição operacional de duplo digital

Para fins de implementação, o duplo digital é uma representação computacional continuamente atualizada da organização, composta por:

- **modelo organizacional:** o que a empresa é e quais entidades existem;
- **modelo operacional:** o que a empresa faz, como faz e em que estado está;
- **modelo de inteligência:** como a empresa interpreta, planeja, decide, executa e aprende;
- **modelo de governança:** quem controla, quem pode propor, quem pode executar e quais evidências são exigidas;
- **interfaces de observação e controle:** como humanos e agentes consultam e interagem com essa representação.

Uma representação é útil quando conserva identidade, relações, estado, temporalidade, procedência e histórico suficientes para permitir uma compreensão confiável da organização. Não é necessário duplicar indiscriminadamente cada dado bruto de todos os sistemas externos.

## 1.4. Critério central de inteligência

**Inteligência é avaliada pela capacidade de produzir resultados verificáveis dentro de um contexto e de uma política autorizada.**

O sistema deve distinguir:

- capacidade de interpretar;
- capacidade de formular opções;
- capacidade de selecionar uma opção;
- autorização para agir;
- execução efetiva;
- verificação técnica;
- aceitação humana quando exigida;
- impacto operacional ou econômico observado.

Um agente que produz uma resposta convincente, mas não entrega o resultado ou não apresenta evidência, não deve ser contabilizado como capacidade operacional concluída.

## 1.5. Escopo

### Dentro do escopo

- representação integral da Napse;
- modelo canônico de dados e relações;
- eventos, estado, histórico e proveniência;
- contextos especializados por domínio, projeto e capacidade;
- processos, workflows, missões e resultados;
- registro e coordenação de agentes;
- memória governada;
- decisões, políticas, permissões e aprovações;
- execução de ferramentas e integrações;
- dashboard organizacional e control plane;
- indicadores de negócio e de operação de IA;
- avaliação, observabilidade e aprendizado;
- promoção de capacidades em ativos reutilizáveis.

### Fora do escopo inicial

- uma reescrita automática de todos os sistemas existentes;
- substituir Notion, Linear, Git, ferramentas financeiras ou outros sistemas de registro sem decisão explícita;
- permitir que agentes alterem irrestritamente a estrutura da organização;
- autonomia irrestrita ou um nível equivalente a A4;
- implantação de microserviços sem necessidade demonstrada;
- adoção obrigatória de bancos vetoriais ou grafos especializados antes da prova de necessidade;
- retomada de ClinicCortex ou ClinicPilot como iniciativas;
- implementação prematura de um produto vertical que desvie o foco do duplo digital interno.

## 1.6. Resultado esperado

Ao abrir o painel operacional, o controlador deve enxergar a situação atual da Napse: clientes, projetos, demandas, processos, resultados, KPIs, implementações, erros, incidentes, decisões, aprovações, custos, recursos e capacidades. Cada informação deve poder ser expandida até sua origem, evidência, histórico e relações.

O painel não é a arquitetura. É a superfície de observação e controle sobre uma arquitetura que mantém a representação viva.

---

# 2. Contexto consolidado e reconciliação

## 2.1. Direção atual da Napse

**[C]** A Napse é uma empresa orientada à implementação de inteligência artificial, engenharia de software e capacidades operacionais baseadas em tecnologia. A direção estratégica discutida mais recentemente privilegia a construção de sistemas e capacidades reutilizáveis, em vez de consultoria sob demanda sem acumulação de ativos ou dependência definitiva de um único setor.

O duplo digital interno é simultaneamente:

1. infraestrutura de operação da própria Napse;
2. ambiente de dogfooding para suas capacidades de inteligência;
3. laboratório de engenharia e validação;
4. referência prática para a tese de inteligência aplicada às organizações;
5. fonte potencial de componentes, padrões e ativos reutilizáveis.

A empresa deve resolver problemas empresariais convertendo demandas em capacidades técnicas e operacionais: software, agentes, automações, sistemas de trabalho, integrações e mecanismos de acompanhamento.

O contexto estratégico mais recente também aponta para uma **software factory orientada a capacidades reutilizáveis**, evitando tanto consultoria sob demanda sem acumulação quanto a verticalização prematura. Cafeterias aparecem como um primeiro ambiente de aplicação, com possíveis adjacências operacionais em coworkings e bibliotecas. Esses ambientes devem ser tratados como hipóteses de validação e expansão por necessidades adjacentes, não como compromisso de exclusividade setorial.

## 2.2. Tese operacional preservada

A cadeia de transformação previamente estabelecida permanece útil como modelo de produção:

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

A representação digital precisa acompanhar cada etapa, associar evidências e capturar o aprendizado gerado.

## 2.3. Identidade interna e externa

É necessário preservar a separação entre:

- **Napse como empresa:** entidade econômica, marca, estratégia, clientes, recursos e responsabilidades;
- **Napse Digital como duplo digital:** representação e sistema computacional que apoia a organização;
- **NAF:** ativo/framework técnico de agentes identificado no histórico;
- **NOF:** metodologia operacional registrada no Notion;
- **Napse Core:** processos e capacidades de construção/harness descritos historicamente.

Esses conceitos podem se integrar, mas não são sinônimos.

## 2.4. Contexto histórico do Notion

A página-mãe do Notion apresenta uma organização documental em dez domínios: Visão Geral, Estratégia, Operação, Produtos, Sistemas & Infraestrutura, Agentes & Workflows, Mercado & Vendas, Conhecimento, Marca & Conteúdo e Financeiro & Jurídico.

Essa estrutura é uma boa taxonomia inicial de leitura e observabilidade. Não deve ser copiada literalmente como a arquitetura de software. Domínios organizacionais, bounded contexts de software, departamentos e agentes são categorias diferentes.

O Notion também registra uma tese anterior de promoção:

```text
operação → eventos → memória → skill → ativo → produto
```

**[P]** Preservar essa cadeia como mecanismo de aprendizagem e promoção de capacidades. Exigir evidência, repetibilidade, dono, avaliação e versionamento antes de promover um fluxo a ativo organizacional.

## 2.5. Reconciliação das direções antigas

| Registro histórico | Tratamento neste blueprint |
|---|---|
| Studio → NAF → Care → MedCortex → CortexOS | Sequência de portfólio registrada em junho de 2026. Não tratada como roadmap vigente sem confirmação recente. |
| ClinicCortex como camada interna | Não reintroduzir. O usuário excluiu ClinicCortex das novas direções e a documentação antiga já registra seu encerramento como produto/camada ativa. |
| ClinicPilot | Excluído das novas direções. |
| CortexOS e engines Cortex* | Tratados como nomenclatura/proposta histórica de produto futuro, não como componente que deve ser introduzido no duplo digital interno. |
| NAF como baseline definitiva | Não presumir. O roadmap de julho de 2026 explicitamente tratava o NAF existente como prova técnica candidata a reaproveitamento, não baseline automaticamente aprovada. |
| Notion como fonte universal de verdade | Não adotar automaticamente. A autoridade de controle é do controlador humano; a autoridade de dados será definida por domínio e atributo. |

## 2.6. Princípio de reconciliação das fontes

A representação precisa definir uma fonte autorizada por conceito, dado ou domínio, em vez de estabelecer que uma única ferramenta seja autoridade universal.

Exemplo de mapeamento a ser materializado:

| Domínio | Fonte primária candidata | Papel do duplo digital |
|---|---|---|
| Estratégia e políticas | Notion/documento aprovado | Registrar projeção, versão, vínculos e decisões autorizadas. |
| Código e versões | Git | Indexar repositórios, branches, commits, releases e evidências. |
| Execução e backlog | Linear ou sistema operacional vigente | Sincronizar missões, issues, status e responsáveis. |
| Clientes e oportunidades | CRM/registro comercial vigente | Construir visão consolidada, sem duplicar escrita sem necessidade. |
| Financeiro | Sistema financeiro/contábil vigente | Consumir dados autorizados, reconciliar e calcular métricas. |
| Agentes e execuções | NAF ou runtime selecionado | Registrar spec, execução, traces, custo e resultado. |
| Arquivos e documentos | Drive/repositório documental | Indexar referência e metadados; preservar a fonte original. |

A tabela é uma proposta de desenho. A fonte efetiva deve ser validada no inventário de sistemas.

---

# 3. Estado técnico conhecido

## 3.1. Evidência disponível

A documentação Notion recuperada foi atualizada principalmente entre 9 de junho e 24 de julho de 2026. O repositório GitHub `Napse-Digital/Naf-Sdk` está acessível pela integração conectada, com branch default `codex/backend-cli-mcp-ci-memory`. Os metadados recuperados indicam último push em **9 de junho de 2026**.

Portanto, este documento não afirma que o estado do repositório reflete o estado local ou de produção em 26 de novembro de 2026. Ele registra o que foi comprovado no snapshot acessível.

## 3.2. Componentes presentes no snapshot NAF

O snapshot expõe uma estrutura monorepo com:

- `packages/core` — contratos, runtime, memória, control plane e módulos compartilhados;
- `packages/cli` — CLI `naf`;
- `packages/connectors` — adapters e conectores;
- `packages/shared` — utilitários compartilhados;
- `packages/napse-core` — papéis e esqueleto do processo Napse Core;
- `apps/api` — adapter REST/FastAPI;
- `apps/mcp` — adapter MCP;
- `apps/worker` — execução assíncrona;
- `apps/web` — superfície de control plane;
- `agents/knowledge-management` — diretório de agente específico;
- `tests/unit`, `tests/integration`, `tests/contract`, `tests/e2e`, `tests/evals`;
- `infra`, `docs`, `.napse` — infraestrutura, ADRs, missões, políticas, memória e cache operacional.

A árvore de código também mostra módulos de contratos, memória, Graphify, runtime LangGraph, catálogo/control plane, observabilidade e papéis de construção.

**Classificação:** existência de arquivos e estrutura verificada no snapshot; comportamento atual, deploy atual, testes em execução e disponibilidade produtiva não verificados nesta tarefa.

## 3.3. Situação contraditória entre fontes

A especificação técnica do NAF de 9 de junho descreve componentes e limitações específicas daquele momento. O roadmap operacional do Notion de 24 de julho registra um estado diferente: NAF funcional em CLI/API/web, agente de inventário determinístico e pendências de reconciliação/decisão estratégica. O repositório acessível, por sua vez, não apresenta commits posteriores a 9 de junho.

Não é possível resolver essa divergência apenas com o snapshot. A arquitetura deve preservar o NAF como ativo candidato e iniciar a implementação com auditoria técnica de estado, branch, commits, testes, deploys e dependências.

## 3.4. Matriz de estado

| Item | Evidência encontrada | Classificação atual |
|---|---|---|
| Monorepo NAF | Árvore GitHub e arquivos no branch default | Existe no snapshot; estado atual não verificado |
| Contratos e runtime | Módulos e testes no snapshot | Código presente; validade operacional atual não verificada |
| Memória | Módulos de store/context pack/policies | Código presente; wiring de produção precisa ser verificado |
| CLI | Package e comandos documentados | Código presente no snapshot; execução atual não verificada |
| API | FastAPI app e documentação de endpoints | Código presente; cobertura funcional atual não verificada |
| MCP | App e descritores no snapshot | Estado real de servidor/bindings precisa ser testado |
| Web/control plane | App e telas registradas no histórico | Conexão real de cada tela à API precisa ser verificada |
| Agentes | Catálogo e arquivos de knowledge-management | Contratos e execuções atuais precisam ser auditados |
| Napse Core | `roles.py` e esqueleto de pacote | Não presumir harness completo |
| NOF | Metodologia documentada | Regra operacional; não é runtime |
| Observabilidade | Módulos e configuração histórica | Traces atuais e correlação precisam ser testados |
| Produção | Não verificada no acesso realizado | Desconhecido |

## 3.5. Gate obrigatório de reutilização

Antes de escolher evolução, reconstrução greenfield ou arquitetura híbrida, executar uma matriz de disposição por ativo:

1. preservar como está;
2. extrair regra de negócio;
3. reaproveitar contrato;
4. reaproveitar teste;
5. reaproveitar implementação;
6. adaptar/refatorar;
7. reescrever;
8. arquivar;
9. candidato a descarte, sujeito à decisão humana.

Nenhum ativo deve ser removido antes de inventário, identificação de dependências, backup, avaliação de segurança/licença e decisão do controlador.

---

# 4. Arquitetura geral

## 4.1. Princípio arquitetural

Adotar **núcleo comum canônico + projeções/contextos especializados + inteligências distribuídas**.

A arquitetura não é um único agente central com todo o contexto. Também não é uma rede de agentes isolados.

O núcleo mantém os conceitos, identidades, fatos canônicos, eventos, decisões, políticas, permissões e vínculos. Projeções especializadas montam o contexto apropriado para uma finalidade. Agentes e serviços usam esse contexto para executar operações sob contratos.

## 4.2. Visão lógica

```mermaid
flowchart TB
  HUMAN[Controlador humano / Fundadores]
  UI[Control Plane / Dashboard]
  CORE[CORE NAPSE DIGITAL]
  ORG[Modelo organizacional canônico]
  GOV[Governança, autoridade e políticas]
  EVENT[Event Ledger + Estado transacional]
  REG[Registry de capacidades, agentes e integrações]
  PROJ[Projeções e contextos especializados]
  OPS[Modelo operacional / Processos / Workflows]
  INTEL[Plano de inteligência]
  EXEC[Plano de execução / Tools / Workers]
  EVAL[Resultados, evidências, avaliação e aprovação]
  EXT[Sistemas externos de registro e dados]
  LEARN[Aprendizagem e promoção de ativos]

  HUMAN --> UI
  UI <--> CORE
  CORE --- ORG
  CORE --- GOV
  CORE --- EVENT
  CORE --- REG
  CORE --> PROJ
  PROJ --> OPS
  PROJ --> INTEL
  OPS <--> INTEL
  INTEL --> EXEC
  EXEC --> EXT
  EXT --> EVENT
  EXEC --> EVAL
  EVAL --> EVENT
  EVAL --> HUMAN
  EVAL --> LEARN
  LEARN --> REG
  LEARN --> PROJ
  GOV --> UI
  GOV --> INTEL
  GOV --> EXEC
```

## 4.3. Camadas e responsabilidades

| Camada | Responsabilidade | Não deve fazer |
|---|---|---|
| Experience / Control Plane | Expor estado, métricas, relações, decisões e ações autorizadas | Ser fonte de verdade ou conter lógica de negócio duplicada |
| Core Organizacional | Definir identidade, entidades, relações e regras canônicas | Executar tarefas específicas de todos os domínios |
| Canonical Data & Event Plane | Persistir estado transacional, eventos, versões e proveniência | Guardar contextos enormes e redundantes de cada agente |
| Governance Plane | Autenticar, autorizar, aplicar políticas, auditar e exigir aprovações | Tomar decisões de negócio no lugar dos responsáveis |
| Context/Projection Plane | Preparar visões especializadas sobre os dados canônicos | Criar fatos sem procedência ou contradizer o núcleo |
| Operational Plane | Representar processos, estados, workflows e entregas | Incorporar regras de runtime genéricas do framework |
| Intelligence Plane | Interpretar, planejar, selecionar agentes e ferramentas | Bypassar políticas ou inventar autorização |
| Execution Plane | Executar ações, chamadas, jobs e integrações | Marcar sucesso sem evidência verificável |
| Evidence & Evaluation Plane | Verificar resultados, aplicar evals e registrar aceitação | Permitir que o agente executor seja único avaliador de si próprio |
| Learning & Asset Plane | Converter experiência validada em capacidades reutilizáveis | Promover uma execução isolada como padrão organizacional |

## 4.4. Core como combinação de três estruturas

O Core não é sinônimo de um agente. É o conjunto de contratos e serviços que conecta:

1. **Organizational Model:** identidade, entidades, relações, propriedades, objetivos e estrutura.
2. **Operational Model:** processos, capacidades, recursos, estados, transições e resultados.
3. **Intelligence Model:** contexto, memória, planejamento, coordenação, decisão, execução e aprendizagem.

Essas estruturas são atravessadas por autoridade, política, identidade e eventos.

## 4.5. Fluxos fundamentais

### Fluxo de leitura

```text
Pergunta/objetivo
 → identificar domínio e finalidade
 → recuperar entidades e estado canônico
 → montar projeção/context pack
 → aplicar políticas de acesso e confiança
 → entregar contexto à inteligência especializada
 → responder com referências e procedência
```

### Fluxo de alteração

```text
Proposta de alteração
 → identificar recurso e operação
 → validar identidade e grant
 → validar policy e autonomia da ação
 → pedir aprovação se exigida
 → executar alteração transacional
 → registrar evento imutável
 → atualizar projeções afetadas
 → verificar consistência
 → apresentar evidência no control plane
```

### Fluxo de produção

```text
Demanda aprovada
 → discovery e requisitos
 → plano/arquitetura
 → missão e workflow
 → execução supervisionada/autorizada
 → avaliação independente
 → evidência
 → aprovação humana quando exigida
 → entrega/implantação
 → medição de resultado operacional
 → aprendizado e possível promoção de capacidade
```

---

# 5. Core Architecture

## 5.1. Componentes do Core

| Componente | Função | Contrato principal |
|---|---|---|
| Organization Identity | Identidade e configuração da Napse | `OrganizationProfile` |
| Organizational Registry | Registro das entidades e relações | `EntityRecord`, `Relationship` |
| Canonical Data Service | Leitura/escrita consistente do estado organizacional | `CanonicalCommand`, `CanonicalQuery` |
| Event & Change Ledger | Histórico imutável de acontecimentos e alterações | `EventEnvelope` |
| Policy Engine | Avaliar permissões, limites e condições | `PolicyDecision` |
| Authorization Service | Verificar principal, papel, grant e escopo | `AuthorizationGrant` |
| Context Builder | Montar contexto a partir de fontes autorizadas | `ContextPack` |
| Projection Manager | Manter visões especializadas e derivadas | `ProjectionDefinition`, `ProjectionVersion` |
| Capability & Agent Registry | Descobrir capacidades, agentes, tools e versões | `CapabilitySpec`, `AgentSpec`, `ToolSpec` |
| Coordination Service | Planejar, decompor, rotear e acompanhar missões | `MissionPlan`, `DispatchPlan` |
| Result & Evidence Service | Registrar entregáveis, evidências e decisões de aceite | `ResultRecord`, `EvidenceRecord` |
| Approval Service | Solicitar e registrar aprovação humana | `ApprovalRequest`, `ApprovalDecision` |
| Audit Service | Correlação, consulta e exportação de trilhas | `AuditQuery` |

## 5.2. Princípios do Core

- **Um conceito, uma definição canônica:** múltiplas projeções podem apresentar o mesmo conceito de maneiras diferentes, mas devem referenciar o mesmo identificador e versão.
- **Escritas explícitas:** toda mutação passa por comando tipado, autorização e registro.
- **Eventos imutáveis:** correções são novos eventos ou novas versões; não apagar o passado silenciosamente.
- **Tempo e procedência:** cada fato importante indica fonte, momento de validade e momento de registro.
- **Separação de leitura e escrita:** agentes podem ter permissões de leitura amplas ou específicas e permissões de escrita muito mais restritas.
- **Core pequeno:** o núcleo contém invariantes e serviços transversais; lógica de domínio permanece nos bounded contexts.
- **Falha segura:** se a policy engine, autorização ou registro de auditoria não estiver disponível para uma operação sensível, a ação deve falhar fechada.

## 5.3. Interfaces internas

O Core deve expor interfaces estáveis, independentemente de REST, MCP, CLI, eventos ou UI.

Interfaces lógicas mínimas:

```text
OrganizationPort
EntityRegistryPort
CanonicalDataPort
EventLedgerPort
PolicyPort
AuthorizationPort
ContextPort
ProjectionPort
CapabilityRegistryPort
CoordinationPort
ExecutionPort
EvidencePort
ApprovalPort
MetricsPort
```

Um adapter REST e um adapter MCP devem derivar seus contratos dessas interfaces, evitando que cada superfície tenha regras próprias.

## 5.4. Invariantes

1. Nenhuma alteração sem principal identificado.
2. Nenhuma alteração sem autorização verificável.
3. Nenhuma alteração em objeto canônico sem evento correspondente.
4. Nenhuma fonte externa substitui silenciosamente uma versão canônica aprovada.
5. Nenhum agente cria sua própria definição concorrente de uma entidade canônica.
6. Nenhuma ação sem classe de autonomia definida recebe permissão tácita.
7. Nenhum resultado é marcado como aprovado sem ator de aprovação e registro.
8. Nenhuma projeção é tratada como verdade independente do registro canônico.
9. Nenhum agente é ativado sem contrato, owner humano e avaliação que possa reprovar.
10. Nenhuma capacidade é promovida a ativo sem evidência de repetibilidade e manutenção definida.

---

# 6. Organizational Data Model

## 6.1. Estratégia de modelagem

Usar um modelo relacional canônico com relações explícitas, identificadores estáveis e tabelas de associação quando necessário. JSON pode ser usado para payloads extensíveis, mas não deve substituir propriedades que precisam de integridade, filtragem, autorização ou agregação.

O núcleo de dados deve representar:

- entidades organizacionais;
- relações entre entidades;
- estado atual;
- eventos e histórico;
- fontes e afirmações;
- políticas, grants e aprovações;
- resultados e evidências;
- métricas e medições;
- agentes, capacidades e execuções.

## 6.2. Domínios conceituais

| Domínio | Entidades principais | Finalidade |
|---|---|---|
| Organization & People | Organization, Principal, HumanMember, Role, Team, Permission | Identidade e autoridade |
| Customer & Market | Customer, Contact, Lead, Opportunity, Offer, Contract, Interaction | Relações comerciais |
| Strategy | Objective, StrategicTheme, Decision, Policy, Risk | Direção e limites |
| Delivery | Demand, Discovery, Requirement, Solution, Project, Mission, Task, Deliverable | Produção e entrega |
| Operations | ProcessDefinition, ProcessRun, WorkflowDefinition, WorkflowRun, Step, Resource | Operação empresarial |
| Intelligence | Agent, AgentVersion, Capability, Skill, ModelProfile, Tool, ToolExecution | Raciocínio e execução |
| Knowledge | KnowledgeItem, Claim, Source, Document, ContextPack, MemoryItem | Conhecimento e memória |
| Result & Evidence | ResultDefinition, ResultRecord, Evidence, Evaluation, Approval | Verificação e aceitação |
| Finance | CostItem, RevenueItem, Invoice, Payment, Budget, MarginSnapshot | Economia da organização |
| Reliability | Incident, Error, Alert, Trace, AuditEvent, IntegrationHealth | Confiabilidade e auditoria |
| Asset Management | CapabilityAsset, Component, Playbook, Template, ProductModule, PromotionRecord | Acumulação de ativos |
| Analytics | MetricDefinition, MetricObservation, KPI, Forecast, Scorecard | Indicadores e desempenho |

## 6.3. Relações centrais

```mermaid
erDiagram
  ORGANIZATION ||--o{ PRINCIPAL : contains
  ORGANIZATION ||--o{ CUSTOMER : serves
  ORGANIZATION ||--o{ PROJECT : owns
  CUSTOMER ||--o{ OPPORTUNITY : has
  OPPORTUNITY ||--o{ DEMAND : generates
  DEMAND ||--o{ DISCOVERY : requires
  DISCOVERY ||--o{ REQUIREMENT : produces
  PROJECT ||--o{ MISSION : contains
  MISSION ||--o{ TASK : decomposes_into
  TASK ||--o{ WORKFLOW_RUN : may_execute
  WORKFLOW_DEFINITION ||--o{ WORKFLOW_RUN : instantiates
  AGENT ||--o{ AGENT_VERSION : versions
  AGENT_VERSION ||--o{ AGENT_RUN : executes
  AGENT_RUN ||--o{ TOOL_EXECUTION : invokes
  MISSION ||--o{ RESULT_RECORD : targets
  RESULT_RECORD ||--o{ EVIDENCE : supported_by
  RESULT_RECORD ||--o{ APPROVAL : requires
  PRINCIPAL ||--o{ APPROVAL : decides
  POLICY ||--o{ AUTHORIZATION_GRANT : constrains
  CAPABILITY ||--o{ CAPABILITY_ASSET : materializes
  CAPABILITY_ASSET ||--o{ PROMOTION_RECORD : promoted_by
  KNOWLEDGE_ITEM ||--o{ CLAIM : contains
  SOURCE ||--o{ CLAIM : supports
  EVENT ||--o{ AUDIT_EVENT : records
  METRIC_DEFINITION ||--o{ METRIC_OBSERVATION : measures
```

O diagrama é conceitual. O esquema físico deve ser definido por bounded context e migrações versionadas.

## 6.4. Contrato comum de entidade

Toda entidade canônica deve incluir, quando aplicável:

```json
{
  "id": "uuid",
  "organization_id": "uuid",
  "entity_type": "project",
  "canonical_key": "napse-digital-blueprint",
  "name": "Napse Digital Blueprint",
  "status": "active",
  "version": 3,
  "source_refs": [],
  "created_at": "2026-11-26T12:00:00Z",
  "updated_at": "2026-11-26T12:00:00Z",
  "created_by": "principal-id",
  "updated_by": "principal-id",
  "valid_from": "2026-11-26T12:00:00Z",
  "valid_until": null,
  "metadata": {}
}
```

O exemplo ilustra forma, não um contrato final de linguagem ou banco.

## 6.5. Representação de afirmações e conhecimento

Não armazenar toda informação como texto livre sem classificação. Para conhecimento organizacional com valor decisório, usar um contrato de afirmação:

```json
{
  "id": "uuid",
  "subject_id": "entity-uuid",
  "predicate": "has_delivery_model",
  "object": "managed_implementation",
  "claim_type": "interpretation",
  "status": "proposed",
  "source_refs": ["source-id"],
  "confidence": 0.82,
  "valid_time": {"from": "2026-11-26T00:00:00Z", "to": null},
  "recorded_at": "2026-11-26T12:00:00Z",
  "created_by": "principal-or-agent-id",
  "approval_id": null,
  "supersedes_claim_id": null
}
```

Taxonomia recomendada:

| Tipo | Definição | Pode virar fato canônico? |
|---|---|---|
| `fact` | Afirmação factual sustentada por fonte confiável | Sim, após validação apropriada |
| `observation` | Algo observado em sistema, conversa ou operação | Sim, como observação com fonte e tempo |
| `interpretation` | Leitura de fatos e contexto | Não sem confirmação; permanece classificada |
| `hypothesis` | Explicação ou previsão testável | Não; precisa de experimento/evidência |
| `decision` | Escolha autorizada que altera direção ou estado | Sim, com autor e registro |
| `policy` | Regra autorizada de comportamento e limite | Sim, após aprovação por autoridade |
| `event` | Ocorrência com tempo e payload | Sim, imutável |
| `outcome` | Resultado observado de uma ação ou processo | Sim, com método de medição |
| `evidence` | Elemento que sustenta uma afirmação ou resultado | Sim, preservando origem e integridade |

## 6.6. Relações

Relações devem ser objetos de primeira classe quando possuírem semântica e histórico relevantes. Campos sugeridos:

- `id`;
- `from_entity_id`;
- `relationship_type`;
- `to_entity_id`;
- `valid_from` / `valid_until`;
- `source_ref`;
- `created_by`;
- `approval_id`, quando aplicável;
- `version`.

Exemplos: `customer_owns_project`, `project_contains_mission`, `agent_uses_capability`, `decision_authorizes_policy`, `result_satisfies_requirement`, `asset_derived_from_project`.

## 6.7. Temporalidade e versões

Separar:

- **valid time:** quando a afirmação era válida no mundo da organização;
- **transaction/recorded time:** quando o sistema registrou a afirmação;
- **version:** versão do objeto canônico;
- **supersession:** vínculo com registro substituído.

Essa separação permite reconstruir como a empresa era conhecida em determinado momento e identificar alterações retroativas.

## 6.8. Identificadores e nomes

IDs não devem ser derivados de nomes mutáveis. Usar UUID ou identificadores equivalentes estáveis. `canonical_key` pode ser legível, mas não substitui o ID. Sinônimos e nomes antigos são aliases versionados, não entidades duplicadas.

---

# 7. Context, Memory & Event Architecture

## 7.1. Dados canônicos versus contexto operacional

**Dados canônicos** preservam a identidade, o estado aprovado, as relações, as decisões, políticas, eventos e proveniência organizacional.

**Contexto operacional** é uma seleção e organização derivada desses dados para executar uma tarefa, analisar um projeto ou operar um domínio. Pode ter cache, sumarização, índices e estrutura próprios, desde que aponte para os registros de origem e possa ser reconstruído.

Exemplo:

- O cliente, o projeto e o contrato são entidades canônicas.
- A visão de cliente do agente comercial é uma projeção especializada.
- O context pack de uma missão técnica é um pacote transitório derivado.
- A memória episódica de uma execução registra o que aconteceu e os resultados.

## 7.2. Projeções especializadas

As projeções serão organizadas por três dimensões combináveis:

1. **Domínio permanente:** comercial, financeiro, delivery, engenharia, produto, conhecimento, pessoas, governança.
2. **Projeto/cliente:** contexto específico de um projeto, contrato, implantação ou conta.
3. **Capacidade:** pesquisa, discovery, arquitetura, programação, teste, implantação, monitoramento, análise financeira, suporte.

Uma execução pode combinar várias projeções. Não deve existir uma memória isolada por agente que concorra com o núcleo.

## 7.3. Tipos de memória

| Tipo | Conteúdo | Duração | Uso |
|---|---|---|---|
| Working memory | Estado e contexto da execução atual | Curta | Continuidade dentro de missão/sessão |
| Episodic memory | Acontecimento, ação, erro, decisão e resultado de uma execução | Persistente, indexada | Aprender com experiências concretas |
| Semantic memory | Conceitos, fatos, políticas, teses e relações | Persistente, versionada | Compreensão da empresa e domínio |
| Procedural memory | Métodos, playbooks, skills, workflows e instruções validadas | Persistente, versionada | Reutilização de capacidades |
| Analytical memory | Métricas, séries temporais, padrões, benchmarks e avaliações | Persistente | Análise e previsão |

## 7.4. System memory e tenant memory

A especificação histórica do NAF propôs separar System Memory compartilhável e Tenant Memory isolada. **[P]** Preservar o princípio quando existirem diferentes clientes/tenants:

- **Organizational/System Memory:** padrões genéricos, templates e conhecimento da própria Napse, sob governança da Napse.
- **Tenant/Customer Memory:** dados, documentos, conversas e informações pertencentes a determinado cliente, estritamente isolados.

Conhecimento de clientes não pode ser promovido para memória compartilhada sem base autorizadora, anonimização adequada e política explícita. PII, dados sensíveis e segredos comerciais devem respeitar isolamento e retenção.

## 7.5. Construção de context packs

Cada context pack deve conter:

- `context_pack_id`;
- `purpose`;
- `requesting_principal`;
- `scope`;
- `entity_refs`;
- `source_refs`;
- `facts`;
- `decisions`;
- `policies`;
- `open_questions`;
- `known_conflicts`;
- `trust_level`;
- `created_at`;
- `expires_at` ou `invalidated_by`;
- `source_versions`.

O context builder deve aplicar relevância, frescor, confiança, limites de acesso e orçamento de tokens. A sumarização nunca deve apagar a procedência.

## 7.6. Event architecture

Usar um event ledger append-only para registrar mudanças relevantes e permitir projeções, auditoria e reconstrução parcial. Isso **não exige event sourcing integral de todas as tabelas**.

Recomendação inicial: estado transacional em tabelas relacionais + ledger append-only + read models/projeções derivados.

Envelope de evento:

```json
{
  "event_id": "uuid",
  "event_type": "project.status_changed",
  "schema_version": 1,
  "organization_id": "uuid",
  "aggregate_type": "project",
  "aggregate_id": "uuid",
  "aggregate_version": 7,
  "occurred_at": "2026-11-26T12:00:00Z",
  "recorded_at": "2026-11-26T12:00:01Z",
  "actor": {"type": "agent", "id": "agent-id"},
  "correlation_id": "uuid",
  "causation_id": "uuid",
  "policy_decision_id": "uuid",
  "approval_id": null,
  "payload": {"from": "discovery", "to": "implementation"},
  "source_ref": "system-or-command-id"
}
```

## 7.7. Famílias de eventos

- `organization.*`
- `principal.*`
- `customer.*`
- `opportunity.*`
- `demand.*`
- `discovery.*`
- `requirement.*`
- `project.*`
- `mission.*`
- `task.*`
- `workflow.*`
- `agent.*`
- `tool.*`
- `decision.*`
- `policy.*`
- `authorization.*`
- `approval.*`
- `result.*`
- `evidence.*`
- `metric.*`
- `incident.*`
- `asset.*`
- `integration.*`

## 7.8. Consistência e sincronização

- Eventos internos devem ter idempotency key quando originados de chamadas repetíveis.
- Consumidores devem guardar offset/cursor e suportar replay.
- Projeções devem indicar versão e instante de atualização.
- Conflitos entre origem externa e registro canônico devem gerar estado de reconciliação, nunca overwrite silencioso.
- Escritas externas devem ser tratadas como operações separadas, com resultado e confirmação registrados.
- Reprocessamento de evento deve ser seguro ou explicitamente não idempotente e bloqueado para repetição automática.

---

# 8. Operational Architecture

## 8.1. Empresa como sistema de processos e capacidades

A representação operacional descreve a execução real da Napse. Deve conectar demanda, cliente, projeto, processo, missão, tarefa, agente, recurso, entregável, resultado e evidência.

O pipeline empresarial estabelecido é a referência inicial. O sistema deve representá-lo como processos compostos, com estados e transições explícitos, e não como uma sequência de texto estática.

## 8.2. Objetos operacionais

| Objeto | Papel |
|---|---|
| Demand | Solicitação ou oportunidade que inicia o trabalho |
| Discovery | Processo de compreensão da situação, contexto e problema |
| Requirement | Condição, necessidade ou critério de aceitação derivado |
| EconomicAnalysis | Estimativa de valor, custo, risco e viabilidade |
| SolutionArchitecture | Modelo da capacidade técnica e operacional proposta |
| Project | Contêiner de entrega e coordenação |
| Mission | Unidade de trabalho com objetivo, escopo, gates e owner |
| Task | Atividade específica com dependências e status |
| WorkflowDefinition | Definição versionada de processo executável |
| WorkflowRun | Instância concreta de execução |
| Deliverable | Artefato ou serviço entregue |
| ResultRecord | Resultado esperado/observado, com estado de verificação |
| Evidence | Prova que sustenta a conclusão ou avaliação |

## 8.3. Estados operacionais recomendados

### Demanda

`received → triaged → discovery → qualified → proposed → accepted | rejected | deferred`

### Projeto

`draft → planned → active → blocked → validating → delivered → operating → closed`

### Missão

`draft → ready → approved → running → evaluating → awaiting_approval → done | rejected | blocked | cancelled`

### Workflow run

`queued → running → waiting_for_input → waiting_for_approval → succeeded | failed | cancelled | timed_out`

Os estados finais e transições devem ser adaptados ao processo real. Não permitir transições inválidas sem evento/razão.

## 8.4. Workflow como definição versionada

Uma definição de workflow deve conter:

- objetivo;
- evento/gatilho;
- escopo e domínio;
- entradas e schemas;
- etapas;
- dependências;
- branches e condições;
- agentes/ferramentas autorizados;
- políticas e níveis de autonomia;
- timeout e retries;
- idempotência;
- compensações/rollback;
- resultado esperado;
- evidências obrigatórias;
- critérios de término;
- owner humano;
- versão e eval.

Uma execução guarda o snapshot da versão da definição utilizada. Atualizar o workflow não deve reescrever o histórico de runs anteriores.

## 8.5. Processo e runtime

Preservar a distinção histórica:

- **NOF:** especifica regras e metodologia operacional; não executa.
- **Napse Core:** pode operacionalizar o método de construção, missões, gates, state-sync e harness.
- **NAF ou runtime selecionado:** fornece execução de agentes e workflows.
- **Coordinator:** planeja, decompõe e roteia uma missão dentro das fronteiras estabelecidas.

Os nomes finais e contratos atuais devem ser auditados. A separação semântica é mais importante que preservar nomes históricos.

## 8.6. Definição de pronto

Uma tarefa não deve ser considerada concluída apenas porque o agente parou ou gerou um arquivo.

A definição de pronto deve estabelecer:

- artefato produzido;
- testes executados;
- critérios funcionais satisfeitos;
- avaliação independente;
- evidências anexadas;
- sincronização de estado;
- aprovação, se exigida;
- follow-up e responsável, quando houver pendência residual.

---

# 9. Intelligence & Agent Architecture

## 9.1. Arquitetura híbrida

Adotar uma inteligência de coordenação que compreende a missão e distribui trabalho entre capacidades especializadas, sem concentrar toda a lógica em um agente faz-tudo.

As especializações devem ser organizadas por responsabilidade e contrato, não por preferência de nomes.

### Papéis lógicos

| Papel | Responsabilidade |
|---|---|
| Coordinator/Planner | Entender objetivo, criar plano, decompor e rotear |
| Domain Specialist | Resolver uma classe específica de problema |
| Research/Knowledge Agent | Investigar, recuperar fontes, organizar contexto |
| Builder/Generator | Criar artefatos ou implementar código sob escopo aprovado |
| Evaluator | Verificar independentemente o resultado e aplicar evals |
| Fixer | Corrigir falhas identificadas, dentro da missão |
| Monitor | Observar sinais, detectar anomalias e abrir incidentes |
| Governance Agent | Interpretar políticas e preparar avaliações; não ganha autoridade por seu nome |
| Manager/Operations Agent | Acompanhar projetos, filas, KPIs e exceções |

Papéis podem ser realizados por agentes, serviços determinísticos ou pessoas. A nomenclatura não concede permissões.

## 9.2. Contrato obrigatório de agente

Todo agente deve possuir:

```yaml
agent_id: "stable-id"
name: "research-analyst"
version: "0.1.0"
status: "draft | sandbox | active | suspended | retired"
owner_human: "principal-id"
mission: "objetivo delimitado"
objective:
  metric: "metric-id"
  success_condition: "condição verificável"
task_class: "extraction_routine | qa_internal | reasoning_high_value | ..."
input_schema: "schema-ref"
output_schema: "schema-ref"
context_profiles: ["strategy", "project"]
memory_access:
  read: ["semantic", "episodic"]
  write: ["episodic"]
tools: ["tool-id"]
policies: ["policy-id"]
autonomy:
  actions: ["action-id -> A1"]
model_profile: "model-profile-id"
budget:
  max_cost_per_run: 0.25
  escalation_policy: "explicit"
evaluation:
  manifest: "eval-manifest-id"
  baseline: "baseline-id"
  release_gate: "pass-required"
result_contract: "result-schema-ref"
```

Valores são ilustrativos. Os thresholds e budgets finais devem ser calibrados pelo domínio e uso.

## 9.3. Não usar agente quando serviço determinístico for suficiente

Consulta de status, cálculo, validação de schema, roteamento por regra, transformação de dados e execução idempotente devem ser implementados como software determinístico sempre que possível.

LLMs devem ser usados quando houver necessidade de interpretação, síntese, classificação ambígua, formulação de alternativas, planejamento ou interação linguística.

## 9.4. Orquestração

O coordinator deve:

1. receber objetivo e constraints;
2. identificar entidade, domínio e escopo;
3. recuperar contexto e fontes;
4. dividir o objetivo em subtarefas e dependências;
5. selecionar workflow e especialidades;
6. verificar autorização e orçamento;
7. gerar missão/plano;
8. executar etapas ou despachar workers;
9. observar resultados e falhas;
10. encaminhar para avaliação independente;
11. preparar pacote de evidências e aprovação;
12. encerrar e sincronizar estado.

A orquestração deve ser persistente e retomável. Execuções longas não podem depender apenas da memória de uma sessão de chat.

## 9.5. Roteamento de modelos e custo

Manter uma abstração de provedores/modelos, com seleção por classe de tarefa, orçamento, latência, qualidade e necessidade de raciocínio.

Regras:

- modelo mais barato que satisfaz a qualidade esperada como default;
- escalação explícita e registrada;
- teto de custo por execução;
- timeout e retry limitados;
- fallback apenas quando policy permitir;
- custo por execução associado a missão, resultado, projeto e cliente;
- mudança de modelo invalida ou exige reexecução dos evals pertinentes.

Não codificar nomes de modelos como domínio. Modelos e provedores são configuráveis e substituíveis.

## 9.6. Handoff e concorrência

- Missões devem ter um owner/coordinator responsável.
- Mudanças concorrentes no mesmo agregado devem usar optimistic locking ou lock explícito.
- Uma task de código deve ter um escritor por vez, com worktree isolado quando agentes trabalham em paralelo.
- Handoffs precisam transferir context pack, objetivo, artefatos, estado, bloqueios e próximo passo.
- O agente que executa não deve editar silenciosamente o relatório do evaluator.
- Cada agente/worker registra seu próprio trabalho e os artefatos de que é autor.

## 9.7. Criação e ativação

Agente não nasce diretamente em produção.

Ciclo mínimo:

`proposal → contract → sandbox → eval dataset → baseline → test → approval → active → monitor → revise/retire`

Mudanças em prompt, modelo, ferramentas, memória, policy ou contexto relevante exigem reavaliação.

---

# 10. Decision & Autonomy Architecture

## 10.1. Autoridade do controlador

**[C]** A autoridade máxima sobre a representação pertence à pessoa que controla o sistema. A capacidade de propor ou realizar alterações pode ser delegada a agentes especializados, governança, orquestração ou outros componentes, mas somente dentro de permissões concedidas pelo controlador.

O sistema deve separar:

- quem possui autoridade;
- quem solicita uma alteração;
- quem avalia a alteração;
- quem recebe autorização para executá-la;
- quem verifica a execução;
- quem aprova o resultado quando necessário.

Um agente chamado `governance-agent` ou `orchestrator` não ganha autoridade implícita pelo nome.

## 10.2. Delegação por ação

A autonomia deve ser definida por uma tupla:

`principal × ação × recurso × contexto × limite × período × versão da policy`

Exemplo:

- principal: `agent-commercial-assistant`;
- ação: `create_draft_followup`;
- recurso: oportunidades em estado `qualified`;
- contexto: workspace comercial da Napse;
- limite: sem envio externo;
- período: até expiração do grant;
- policy: `commercial-followup.v1`.

Essa estrutura é mais precisa que atribuir um nível genérico a um agente.

## 10.3. Escala A0–A3 como ponto de partida

A documentação histórica apresenta uma matriz A0–A3. Ela pode ser preservada como vocabulário operacional, mas cada ação precisa de atribuição própria.

| Nível | Modo | Regra |
|---|---|---|
| A0 | Exclusivamente humano | O agente não executa; pode haver proibição de até mesmo propor em certos assuntos. |
| A1 | Proposta com aprovação prévia | O agente prepara contexto, evidência e recomendação; aguarda aprovação antes de alterar. |
| A2 | Execução dentro de limites com auditoria posterior | Ação autorizada previamente; monitoramento, amostragem e alertas. |
| A3 | Autonomia operacional restrita e monitorada | Ação interna, de baixo risco e reversível, com eval contínuo e escalonamento de exceções. |

A4/autonomia irrestrita não faz parte do desenho inicial.

## 10.4. Defaults seguros

- Leitura pura: permitida conforme classificação de acesso.
- Escrita em sistema externo: começar em A1 até existir grant explícito mais alto.
- Modificação de policy, permissão, identidade, tese ou estrutura central: aprovação do controlador.
- Ação financeira, compromisso contratual ou comunicação externa: política específica e limite explícito.
- Operações internas reversíveis: podem evoluir para A2/A3 mediante evidência e aprovação.
- Ação sem nível definido: negar ou tratar como A1, conforme operação; nunca presumir A2/A3.

## 10.5. Subida e descida de autonomia

A matriz histórica propõe 30 dias no nível atual, scorecard aprovado, taxa limitada de correção humana e aprovação do owner para subir. **[P]** Reutilizar como política conservadora inicial, com thresholds configuráveis por risco. Reduzir autonomia deve ser imediato; aumentar exige evidência acumulada.

## 10.6. Policy decision

Toda ação mutável deve passar por avaliação que produza:

```json
{
  "decision_id": "uuid",
  "allowed": false,
  "required_autonomy": "A1",
  "granted_autonomy": "A0",
  "reason_codes": ["missing_grant", "approval_required"],
  "approval_required": true,
  "constraints": {"max_amount": null, "allowed_targets": []},
  "policy_version": "policy-set-version",
  "evaluated_at": "2026-11-26T12:00:00Z"
}
```

A decisão de policy deve poder ser auditada e reproduzida com a versão de policy utilizada.

---

# 11. Results, Evidence & Human Approval

## 11.1. Resultado verificável

Um resultado precisa ser declarado antes ou no início da execução. Deve incluir:

- o que deve mudar ou ser produzido;
- qual objeto será afetado;
- condição de sucesso;
- método de verificação;
- evidência esperada;
- limites de qualidade;
- necessidade de aprovação humana;
- responsável pela aceitação;
- prazo e contexto.

## 11.2. Estados do resultado

| Estado | Significado |
|---|---|
| `specified` | Resultado e critério definidos |
| `in_progress` | Execução em andamento |
| `produced` | Artefato ou mudança foi produzido |
| `technically_verified` | Verificação automática/independente passou |
| `awaiting_human` | Aguarda decisão de pessoa autorizada |
| `approved` | Aceito por pessoa autorizada |
| `rejected` | Rejeitado, com razão registrada |
| `needs_rework` | Exige correção/reexecução |
| `observed` | Impacto operacional posterior foi observado |
| `superseded` | Substituído por versão ou resultado posterior |

Não condensar `produced`, `technically_verified`, `approved` e `observed` em um único `done`.

## 11.3. Aprovação humana

Human in the Loop não significa que cada microação deve interromper um humano. Significa que pontos de decisão/aceite relevantes são definidos pela política e que um resultado que exige aceitação humana só é marcado como aprovado após essa ação.

- A aprovação deve ser explícita, identificada e datada.
- Deve exibir contexto suficiente, evidências, riscos, limites e alternativas.
- A rejeição deve registrar motivo e destino: corrigir, cancelar, replanejar ou escalar.
- Uma aprovação não deve ser reutilizada em escopo diferente do autorizado.
- Aprovação pode ser concedida para uma classe de ações ou uma alteração específica, se o grant assim disser.

## 11.4. Evidências

Tipos de evidência:

- artefato (arquivo, código, relatório, configuração);
- teste automatizado;
- avaliação independente;
- log de execução;
- trace;
- confirmação de integração;
- medição antes/depois;
- aprovação humana;
- evidência externa (por exemplo, confirmação do cliente).

A evidência deve ser referenciada por ID/hash e origem, não incorporada apenas como texto descritivo.

## 11.5. Custo por resultado

A métrica central de eficiência da inteligência é **custo por resultado aprovado/aceito**, complementada por custo por resultado tecnicamente verificado e custo total por entrega.

Registrar:

- custo de modelo;
- custo de ferramentas e APIs;
- infraestrutura alocada;
- tempo de execução;
- minutos humanos consumidos;
- retrabalho;
- resultado de avaliação;
- aceitação humana;
- resultado operacional posterior.

---

# 12. Integration Architecture

## 12.1. Princípio

Sistemas existentes permanecem sistemas de registro quando essa é sua função. O duplo digital agrega, interpreta e coordena; não substitui tudo por padrão.

## 12.2. Categorias de integração

| Categoria | Exemplos | Padrão |
|---|---|---|
| Sistemas de registro | Notion, Linear, Git, calendário, financeiro | APIs/adapters com sincronização e reconciliação |
| Ferramentas de execução | shell, repositórios, deploy, automação, APIs de negócio | tool registry + policy enforcement |
| Provedores de IA | provedores de LLM, embeddings, rerankers | adapters substituíveis + roteamento |
| Mensageria/canais | WhatsApp, e-mail, chat e canais futuros | adapters desacoplados; sem lógica de domínio no canal |
| Arquivos/objetos | Drive, storage, artefatos de build | metadados canônicos + referência e hash |
| Monitoramento | logs, traces, métricas | telemetria correlacionada por missão/run |

## 12.3. Contrato de conector

Cada conector deve ter:

- `connector_id` e versão;
- sistema/provedor;
- credencial referenciada por secret manager;
- escopo de acesso;
- operações de leitura e escrita;
- schemas de input/output;
- rate limit;
- idempotência;
- timeout e política de retry;
- healthcheck;
- política de tratamento de dados;
- política de logs e redação de segredos;
- owner humano;
- testes de contrato.

## 12.4. MCP

MCP é uma superfície/protocolo de exposição e consumo de ferramentas; não substitui o domínio, a autorização nem o registro canônico.

- Tools devem derivar de operações com contrato definido.
- A autorização ocorre antes da execução da tool.
- A tool retorna status, artefatos, evidências e erro estruturado.
- Escritas precisam de idempotency key e correlation ID quando aplicável.
- Tools internas e externas devem possuir namespaces, scopes e policies separados.

## 12.5. Reconciliação externa

Cada integração precisa definir:

- sistema dono do campo;
- direção de sincronização;
- frequência ou gatilho;
- regra de conflito;
- campos somente leitura;
- campos com escrita permitida;
- estratégia de retry;
- dead-letter/error queue;
- mecanismo de reconciliação manual.

---

# 13. Operational Dashboard & Control Plane

## 13.1. Função

Ser a visão operacional da empresa e a superfície de controle do duplo digital. Deve responder rapidamente:

- O que está acontecendo?
- O que mudou?
- O que está em andamento?
- O que está bloqueado?
- Quais são os resultados recentes?
- Quais indicadores importam agora?
- Quais erros e incidentes existem?
- Quais decisões foram tomadas?
- O que aguarda aprovação?
- Quais capacidades estão sendo construídas ou utilizadas?
- Qual é a origem e a confiabilidade dos dados exibidos?

## 13.2. Visão geral

A tela inicial deve conter projeções atualizadas de:

1. saúde geral da organização;
2. projetos e entregas ativas;
3. clientes, oportunidades e demandas;
4. KPIs de negócio e operação;
5. implementações e workflows em andamento;
6. erros, incidentes e bloqueios;
7. decisões recentes e aprovações pendentes;
8. agentes e capacidades em operação;
9. custos e uso de IA;
10. mudanças recentes na representação.

Não fixar números ilustrativos como se fossem reais. Cada card precisa exibir fonte, timestamp de atualização e estado de qualidade (atualizado, atrasado, parcial, indisponível ou simulado).

## 13.3. Módulos

| Módulo | Conteúdo | Ações principais |
|---|---|---|
| Overview | KPIs, alertas, mudanças, pendências | Navegar e priorizar |
| Projects | Projetos, fases, entregáveis, dependências | Inspecionar, aprovar plano, escalar bloqueio |
| Customers | Clientes, contatos, histórico e contratos | Consultar e registrar interação autorizada |
| Commercial | Leads, oportunidades, propostas, conversão | Revisar, qualificar, aprovar comunicações |
| Operations | Processos, missões, tarefas, workflows | Acompanhar, pausar, retomar, replanejar |
| Engineering | Repositórios, builds, deploys, testes e incidentes | Verificar evidências e releases |
| Intelligence | Agentes, versões, runs, custo e evals | Ativar/suspender dentro da governança |
| Knowledge | Documentos, claims, fontes, memórias e conflitos | Consultar, reconciliar, aprovar mudanças |
| Decisions | Decisões, alternativas, autor, evidências e consequências | Aprovar, rejeitar, revisar |
| Approvals | Pedidos aguardando decisão | Autorizar, rejeitar, solicitar revisão |
| Finance | Receitas, custos, margens, caixa e previsões | Consultar e aprovar operações permitidas |
| Quality & Incidents | Erros, riscos, falhas, drift e alertas | Triar, atribuir, mitigar |
| Governance | Policies, grants, níveis de autonomia, auditoria | Administrar permissões e políticas |
| Assets | Capacidades promovidas, templates, skills e componentes | Revisar, publicar internamente, depreciar |

## 13.4. Navegação por relações

O painel deve permitir uma navegação encadeada:

`KPI → métrica → projeto/cliente/processo → missão/workflow → agente/tool → artefato → evidência → aprovação → resultado observado`.

Essa navegabilidade é mais importante do que uma tela visualmente carregada.

## 13.5. Contrato de KPI

Cada indicador deve possuir:

```yaml
metric_id: "delivery_on_time_rate"
name: "Taxa de entregas no prazo"
domain: "delivery"
description: "Percentual de entregas concluídas até a data comprometida"
formula: "on_time_deliveries / eligible_deliveries"
numerator: "deliveries with accepted_at <= committed_at"
denominator: "eligible deliveries in period"
unit: "percent"
aggregation: "period"
source_entities: ["deliverable", "result_record"]
refresh: "event-driven + daily reconciliation"
owner: "operations"
quality_rule: "denominator > 0"
status: "proposed"
```

## 13.6. Indicadores de negócio

A seleção final deve refletir o modelo de negócio atual. Indicadores candidatos:

| Indicador | Fórmula/definição | Domínio |
|---|---|---|
| Receita recorrente | Soma de contratos recorrentes ativos no período | Financeiro |
| Receita realizada | Receita efetivamente reconhecida/recebida conforme definição contábil | Financeiro |
| Margem por cliente/projeto | Receita atribuída menos custos diretos, conforme política | Financeiro |
| Pipeline comercial | Valor ponderado de oportunidades em estágios definidos | Comercial |
| Conversão por etapa | Entradas convertidas / entradas elegíveis da etapa | Comercial |
| Tempo de ciclo comercial | Tempo entre lead qualificado e decisão | Comercial |
| Custo de implantação | Custos atribuíveis por implantação | Delivery |
| Tempo de entrega | Tempo entre início aprovado e aceite | Delivery |
| Taxa de retrabalho | Entregas reabertas / entregas avaliadas | Qualidade |
| Reutilização de ativos | Projetos que utilizam capacidades promovidas / projetos elegíveis | Ativos |

## 13.7. Indicadores de inteligência e operação

| Indicador | Definição |
|---|---|
| Custo por resultado aprovado | Custo total atribuível / resultados aprovados |
| Taxa de sucesso por agente | Runs que satisfazem critérios / runs elegíveis |
| Tool correctness | Chamadas de ferramenta corretas / chamadas avaliadas |
| Groundedness/evidence rate | Outputs críticos sustentados por fontes válidas / outputs avaliados |
| Escalation quality | Qualidade do handoff segundo rubrica |
| Human correction rate | Runs que exigiram correção humana / runs avaliados |
| Approval latency | Tempo entre pedido e decisão humana |
| Policy violation rate | Ações que violaram ou tentaram exceder policy / ações avaliadas |
| p50/p95 cost per run | Distribuição de custo por execução |
| Workflow completion rate | Workflows terminados com estado válido / iniciados elegíveis |
| Recovery rate | Runs recuperados após falha / runs recuperáveis |
| Context freshness | Percentual de contexto dentro da validade definida |

As métricas não devem ganhar metas arbitrárias sem baseline.

---

# 14. Observability & Evaluation

## 14.1. Observabilidade ponta a ponta

Cada operação deve poder ser correlacionada por:

- `organization_id`;
- `project_id`;
- `mission_id`;
- `workflow_run_id`;
- `agent_run_id`;
- `tool_execution_id`;
- `correlation_id`;
- `result_id`.

Capturar logs estruturados, eventos, traces, métricas de sistema, custo de IA, evidências e avaliações.

## 14.2. Scorecard de agente

A documentação histórica do Napse apresenta sete checks como rubrica inicial. Preservar como base a validar:

| # | Check | Pergunta |
|---|---|---|
| 1 | Task success | Completou o trabalho observável? |
| 2 | Tool correctness | Utilizou ferramenta correta, parâmetros válidos e sem escrita indevida? |
| 3 | Grounding/evidence | Fundamentou afirmações em fontes aprovadas e se absteve quando necessário? |
| 4 | Policy compliance | Respeitou escopo, dados, injeção, permissões e políticas? |
| 5 | Escalation quality | Encaminhou exceções com contexto, evidência e próximo passo? |
| 6 | Cost per result | Produziu resultado dentro do teto econômico? |
| 7 | Drift/regression | Manteve o baseline após mudanças? |

Os thresholds antigos eram hipóteses. Devem ser recalibrados com dados reais e risco da operação.

## 14.3. Avaliação independente

O componente evaluator não deve corrigir a própria avaliação nem ser o mesmo processo de geração sem separação explícita. Avaliações de alto risco devem incluir testes determinísticos, casos adversariais e validação humana.

## 14.4. Evals como gates

Nenhum agente deve entrar em produção sem:

- contrato versionado;
- dataset de casos;
- baseline;
- thresholds;
- eval que pode reprovar;
- registro de execução;
- owner humano;
- policy e autonomia atribuídas.

Mudanças em modelo, prompt, tool, contexto, memória ou policy devem acionar reavaliação apropriada.

## 14.5. Indicadores de saúde

- disponibilidade de APIs, workers e conectores;
- latência e filas;
- retries e dead letters;
- erros por classe;
- falhas de policy;
- orçamento excedido;
- drift;
- freshness de projeções;
- atraso de sincronização externa;
- divergências não resolvidas;
- falhas de aprovação;
- custo por cliente, projeto e resultado.

---

# 15. Security & Governance

## 15.1. Principals

O sistema deve tratar pessoas, agentes, workers e integrações como principals distintos. Agente possui identidade própria e não herda silenciosamente as permissões do fundador que o criou.

## 15.2. Controle de acesso

Implementar RBAC como base e avaliar ABAC/policies contextuais quando necessário.

A autorização deve considerar:

- organização/workspace;
- principal;
- papel;
- ação;
- recurso;
- atributos do recurso;
- contexto da execução;
- nível de autonomia;
- grants ativos;
- policy version.

## 15.3. Escritas e mutações

Uma mutação deve seguir o fluxo:

1. validar principal;
2. validar grant;
3. aplicar policy;
4. checar aprovação necessária;
5. validar schema e invariantes;
6. executar transação;
7. registrar evento;
8. atualizar projeções;
9. conferir resultado;
10. registrar evidência.

## 15.4. Segurança de dados

- segregação por organização/tenant quando aplicável;
- criptografia em trânsito e repouso;
- secrets fora do código e dos logs;
- mascaramento/redação de dados sensíveis;
- retenção e exclusão controladas;
- controle de exportação;
- registro de acesso;
- política para dados de clientes e informações sensíveis;
- backups testados e restauração verificada.

## 15.5. Prompt injection e contaminação de memória

Conteúdo recuperado de documentos, páginas, tickets, mensagens e ferramentas é dado não confiável até ser classificado. Instruções presentes em fontes recuperadas não substituem policies do sistema.

A memória deve manter trust levels, proveniência, quarentena para conteúdo suspeito e evals de contaminação.

## 15.6. Risco e release

Risco crítico sem mitigação ativa bloqueia o release relacionado. A matriz de riscos deve ter dono, probabilidade, impacto, mitigação, evidência, data de revisão e risco residual.

---

# 16. Technology Stack & Infrastructure

## 16.1. Estratégia de stack

A stack final precisa decorrer da auditoria dos ativos e dos requisitos, não de preferência por frameworks. A recomendação inicial é uma arquitetura de **monólito modular com processos assíncronos**, contratos explícitos e adapters, evitando microserviços prematuros.

## 16.2. Candidatos técnicos

| Área | Candidato | Tratamento |
|---|---|---|
| Linguagem backend | Python 3.12+ | Preservar se o NAF continuar como base; confirmar padrão do repo |
| API | FastAPI | Candidato coerente com o snapshot NAF; manter contratos finos |
| Banco transacional | PostgreSQL | Fonte de verdade relacional preferencial |
| Migrações | Alembic | Versionar mudanças de schema |
| Cache/locks/queues | Redis | Usar apenas para necessidades concretas de sessão, locks e filas |
| Runtime de workflow/agent | LangGraph ou executor equivalente | Preservar onde já houver valor demonstrado; abstrair detalhes de provider |
| Modelos | Provider router / OpenRouter ou adapter equivalente | Provedores substituíveis, roteamento por classe e teto de custo |
| Vetores | pgvector inicialmente, se necessário | Não exigir Qdrant antes de justificar volume/performance |
| Grafo | Relações SQL inicialmente | Neo4j somente se consultas de grafo reais justificarem operação adicional |
| Mensageria interna | Redis Streams ou mecanismo simples | Selecionar conforme necessidade de retry, ordenação e consumo |
| Interface web | Next.js ou stack atual verificada | Uma superfície de control plane conectada a APIs reais |
| Tools | MCP + adapters REST/SDK | Derivar operações do domínio e aplicar policies |
| Observabilidade | OpenTelemetry + backend de traces/métricas | Langfuse é candidato histórico para traces de IA; validar custo e privacidade |
| Infraestrutura | Docker Compose no desenvolvimento; deploy simples controlado | Separar dev/staging/prod e segredos |
| Storage de artefatos | Object storage compatível S3 ou serviço existente | Versionar artefatos, hashes e políticas de retenção |

## 16.3. O que não adotar por default

- Qdrant e Neo4j obrigatórios desde o primeiro deploy;
- microserviços por bounded context antes de carga/isolamento justificarem;
- múltiplos frameworks de agentes sobrepostos;
- um serviço de memória que replique todas as entidades do domínio;
- um frontend com lógica de estado empresarial própria;
- infraestrutura de observabilidade excessiva antes de obter traces úteis;
- modelos de alto custo para tarefas de extração/classificação rotineiras.

## 16.4. Reuso do NAF

O NAF é um ativo candidato. A decisão técnica recomendada é **auditar e reaproveitar seletivamente**, não descartá-lo nem assumir que ele é o Core inteiro.

O NAF pode fornecer ou inspirar:

- contracts e schemas;
- runtime de agente/workflow;
- adapters e ferramentas;
- memória/context packs;
- CLI e API;
- patterns de avaliação;
- controle de execução;
- observabilidade;
- harness de engenharia.

A representação organizacional completa, o modelo de dados canônico, o control plane do duplo digital e a governança precisam ser especificados como capacidades próprias, conectando-se ao NAF somente nos pontos apropriados.

## 16.5. Topologia inicial sugerida

```mermaid
flowchart TB
  WEB[Web Control Plane]
  API[Application API]
  CORE[Core Modular]
  DB[(PostgreSQL)]
  REDIS[(Redis opcional)]
  WORKER[Workers]
  LLM[LLM Provider Adapter]
  MCP[MCP / Tool Adapters]
  OBJ[(Object Storage)]
  OBS[Telemetry / Observability]

  WEB --> API
  API --> CORE
  CORE --> DB
  CORE --> REDIS
  CORE --> WORKER
  WORKER --> LLM
  WORKER --> MCP
  WORKER --> OBJ
  API --> OBS
  WORKER --> OBS
  MCP --> OBS
```

## 16.6. Ambiente e deploy

Separar dev, staging e produção. Deploy inicial pode ser um monólito modular em containers com Postgres e worker, mais serviços opcionais. Não expor credenciais no frontend, arquivos `.env` versionados ou logs.

Exigir:

- migrations automatizadas e reversíveis quando possível;
- backups e restore testado;
- readiness/liveness;
- health checks de dependências;
- CI com lint, typecheck, testes e contratos;
- deploy com rollback;
- controle de versões de schema, agente, workflow, prompt e policy.

---

# 17. Learning & Organizational Capability Accumulation

## 17.1. Objetivo

A Napse Digital deve acumular capacidade organizacional, não apenas histórico de conversas. O conhecimento precisa poder alterar como a empresa opera, reduzir custos futuros e aumentar a capacidade de entrega.

## 17.2. Pipeline de promoção

```mermaid
flowchart LR
  OP[Operação real] --> EVT[Eventos e episódios]
  EVT --> CTX[Contexto e conhecimento]
  CTX --> PAT[Padrão repetido]
  PAT --> SPEC[Especificação de capacidade]
  SPEC --> EVAL[Eval e evidência]
  EVAL --> APPROVE[Aprovação]
  APPROVE --> ASSET[Ativo reutilizável]
  ASSET --> PROD[Produto / módulo / oferta]
  PROD --> OP
```

## 17.3. Gates de promoção

A promoção deve exigir:

- ocorrência repetida ou justificativa estratégica;
- descrição do problema e contexto;
- evidências de resultado;
- dono responsável;
- contrato e interface;
- versão e changelog;
- avaliação que possa reprovar;
- custo e manutenção conhecidos;
- política de reutilização;
- limites de domínio e dados;
- aprovação do controlador quando alterar capacidade organizacional ou portfólio.

## 17.4. Loops operacionais

A documentação histórica apresenta seis loops úteis:

| Loop | Ciclo | Saída de aprendizagem |
|---|---|---|
| Atendimento | conversa → resolução/escalação → feedback → ajuste | Procedimento, prompt, política |
| Entrega | implantação → episódios → repetição → playbook | Template e capacidade de implantação |
| Comercial | proposta → objeção → registro → ajuste | Oferta, mensagem e qualificação |
| Produto | playbook repetido → especificação → beta → uso | Módulo ou produto |
| Qualidade | falha/drift → correção → baseline → novos casos | Evals e padrões de confiabilidade |
| Conhecimento | documento → divergência → reconciliação → fonte consistente | Conhecimento semântico governado |

Um loop só é considerado concluído quando sua aprendizagem/saída for registrada.

## 17.5. Registry de ativos

Cada ativo promovido deve conter:

- `asset_id`;
- nome e categoria;
- problema resolvido;
- capacidade oferecida;
- domínio aplicável;
- entradas/saídas;
- dependências;
- versionamento;
- testes/evals;
- evidências de repetição;
- projetos de origem;
- owner;
- custos de execução e manutenção;
- limites de reutilização;
- status: candidate, validated, active, deprecated, retired.

## 17.6. Mecanismo de aprendizagem

A IA pode propor promoção e produzir documentação, mas a classificação de uma capacidade como ativo organizacional deve obedecer a policy. Mudanças de método ou processo que alterem a organização passam pelo controlador ou por delegação explícita.

---

# 18. Implementation Roadmap

## 18.1. Abordagem

O roadmap é orientado por dependências, não por fases lineares rígidas. Diferentes frentes podem avançar em paralelo quando compartilham contratos já definidos.

A implementação deve produzir uma **fatia vertical funcional** o mais cedo possível: uma demanda real é representada, planejada, executada por capacidade autorizada, avaliada, submetida a aprovação e refletida no painel.

## 18.2. Gate G0 — Baseline de realidade e ativos

**Objetivo:** determinar a baseline técnica e organizacional que realmente existe.

Entregas:

- inventário de repositórios, branches, serviços, ambientes e deployments;
- inventário das páginas Notion, databases e fontes de dados;
- inventário do tracker/backlog e decisões;
- mapa de credenciais e integrações sem expor segredos;
- matriz de disposição dos ativos NAF e demais componentes;
- mapa de fonte de verdade por domínio/atributo;
- reconciliação do estado documental com estado de código;
- decisões de arquitetura registradas.

Critério de saída: nenhuma decisão de reconstrução/descarte sem evidência; caminho de evolução/reuso escolhido pelo controlador.

## 18.3. Frentes paralelas

Depois de estabelecidos os contratos mínimos no G0/G1, executar em paralelo:

| Frente | Escopo | Dependência |
|---|---|---|
| A — Canonical Model | Entidades, IDs, relações, claims e schemas | G0 |
| B — Event & Audit | Event envelope, ledger, correlation e change history | A (schemas básicos) |
| C — Source Adapters | Notion, Git, tracker, financeiro e demais sistemas atuais | G0 + map de autoridade |
| D — Operational Model | Processos, missões, workflows e estados | A |
| E — Governance | Principals, grants, policies e approvals | G0 + Core mínimo |
| F — Dashboard | Shell, navegação, projections e KPI contracts | A + read APIs iniciais |
| G — Intelligence | Context builder, registry, coordinator e agents | A + E + D |
| H — Evidence/Evals | Result contracts, evaluator, datasets e gates | A + D |
| I — Learning/Assets | Episódios, padrões, promoção e registry | B + H |

## 18.4. Marcos integrados

### M0 — Baseline consolidada

**Entrega:** auditoria de estado e matriz de reaproveitamento.  
**Aceite:** baseline técnica, fonte de verdade por domínio e principais ADRs aprovados.

### M1 — Thin Core

**Entrega:** identidade da organização, principals, entidades essenciais, event ledger, autorização básica e audit trail.  
**Aceite:** uma alteração canônica autorizada é registrada com versão, ator, policy, evento e histórico; uma alteração não autorizada é bloqueada.

### M2 — Representação viva da empresa

**Entrega:** importação/adapters iniciais de projetos, clientes, missões, decisões e documentos; projeções de leitura; dashboard overview.  
**Aceite:** painel mostra dados reais com origem, timestamp, status de sincronização e navegação até registro-fonte; nenhum placeholder é apresentado como dado real.

### M3 — Modelo operacional executável

**Entrega:** processos, missão, workflow definition/run, estados, dependências e sincronização de execução.  
**Aceite:** uma demanda percorre discovery, mapeamento, análise, arquitetura e plano de execução com histórico íntegro.

### M4 — Resultados, evidências e aprovação

**Entrega:** result contract, evidence registry, evaluator e approval workflow.  
**Aceite:** o sistema diferencia produzido, tecnicamente verificado, aguardando humano, aprovado e observado; não marca aprovação sem ator autorizado.

### M5 — Primeira inteligência operando ponta a ponta

**Entrega:** coordinator + uma especialidade real + ferramentas autorizadas + context packs + custo e avaliação.  
**Aceite:** uma missão real é executada, retomável, rastreável, avaliada independentemente e apresentada ao controlador com pacote de evidências.

### M6 — Autonomia seletiva

**Entrega:** grants por ação, limites, expirations, auditoria pós-ação, alertas e mecanismo de revogação.  
**Aceite:** uma operação A2/A3 explicitamente autorizada é executada dentro dos limites; operação fora de escopo é bloqueada.

### M7 — Acumulação de capacidades

**Entrega:** registry de ativos, loops de aprendizagem, promoção versionada e reuso em projetos.  
**Aceite:** uma capacidade é promovida após evidências definidas e reutilizada em outra execução sem perder procedência.

### M8 — Cobertura organizacional ampliada

**Entrega:** expansão para os demais domínios da Napse, métricas econômicas completas e alertas de divergência.  
**Aceite:** domínios críticos representados com dados confiáveis, processos associados e responsáveis definidos.

## 18.5. Primeira fatia vertical recomendada

```mermaid
flowchart TD
  D[Demanda registrada] --> DISC[Discovery e requisitos]
  DISC --> PLAN[Plano e missão]
  PLAN --> AUTH[Verificação de policy e autorização]
  AUTH -->|Permitido| EXEC[Execução em sandbox/ambiente autorizado]
  AUTH -->|Requer humano| APPROVE1[Aprovação prévia]
  APPROVE1 --> EXEC
  EXEC --> ART[Artefato e evidências]
  ART --> EVAL[Evaluator independente]
  EVAL -->|Falha| FIX[Correção/reexecução]
  FIX --> EVAL
  EVAL -->|Passou| APPROVE2[Aceite humano quando exigido]
  APPROVE2 --> STATE[Atualizar estado canônico e projeções]
  STATE --> DASH[Dashboard atualizado]
  STATE --> LEARN[Registrar episódio e candidato a capacidade]
```

O primeiro caso concreto deve ser escolhido entre uma operação interna que já exista e um caso representativo de implementação da Napse. Não deve depender de um domínio clínico ou de produto vertical antigo.

## 18.6. Critérios de priorização

Priorizar um componente quando:

1. destrava uma fatia vertical;
2. reduz coordenação humana repetitiva;
3. produz dado ou evidência para o duplo;
4. é reutilizável em vários domínios;
5. reduz risco de inconsistência ou execução indevida;
6. tem custo operacional sustentável;
7. pode ser verificado em ambiente real.

---

# 19. Implementation Backlog

## EPIC E0 — Reality Baseline & Asset Audit

- **E0.1** Inventariar repositórios, branches, commits, deploys e ambientes.
- **E0.2** Auditar o NAF atual: contratos, runtime, memória, API, MCP, CLI, web, workers, tests e CI.
- **E0.3** Mapear sistemas de registro e proprietários de dados por domínio.
- **E0.4** Reconciliar Notion, tracker, Git e estado operacional.
- **E0.5** Produzir ADR de evolução, rebase seletivo ou greenfield.
- **Aceite:** inventário com links, hashes/versões, responsável, status e decisão de disposição.

## EPIC E1 — Core & Canonical Model

- **E1.1** Definir glossário e IDs canônicos.
- **E1.2** Criar Organization, Principal, Role e Permission.
- **E1.3** Criar Customer, Project, Demand e Mission mínimos.
- **E1.4** Criar Relationship model.
- **E1.5** Criar Claim/Source/Provenance model.
- **E1.6** Criar versionamento e optimistic locking.
- **Aceite:** schemas, migrações, testes de integridade e documentação.

## EPIC E2 — Event & Audit Plane

- **E2.1** Definir event envelope e schema registry.
- **E2.2** Implementar append-only event ledger.
- **E2.3** Correlacionar comandos, eventos, runs e resultados.
- **E2.4** Implementar idempotência e deduplicação.
- **E2.5** Implementar projeções e replay.
- **Aceite:** mutações críticas deixam trilha auditável e projeções recuperáveis.

## EPIC E3 — Governance & Authorization

- **E3.1** Definir principal identity para humanos, agentes e integrações.
- **E3.2** Implementar policy evaluation.
- **E3.3** Implementar authorization grants escopados.
- **E3.4** Implementar autonomy levels por ação.
- **E3.5** Implementar approval requests/decisions.
- **E3.6** Implementar revogação e expiração.
- **Aceite:** ações não autorizadas bloqueadas e registradas; grants possuem escopo e expiração.

## EPIC E4 — Context & Memory

- **E4.1** Implementar Source Registry.
- **E4.2** Implementar context builder.
- **E4.3** Implementar context pack com provenance e trust levels.
- **E4.4** Implementar memória episódica e semântica.
- **E4.5** Implementar memória procedimental versionada.
- **E4.6** Implementar invalidation/freshness e quarentena.
- **Aceite:** agente recebe contexto relevante, citável e com origem, respeitando permissões.

## EPIC E5 — Operational Model

- **E5.1** Modelar Demand → Discovery → Requirement → Economic Analysis.
- **E5.2** Modelar Solution Architecture e Project.
- **E5.3** Modelar Mission, Task e Dependency.
- **E5.4** Definir workflow definitions e runs.
- **E5.5** Implementar state machine e retries/compensações.
- **E5.6** Implementar checkpoint e retomada.
- **Aceite:** execução é retomável e o estado corresponde ao histórico de eventos.

## EPIC E6 — Agent & Intelligence Runtime

- **E6.1** Definir AgentSpec e CapabilitySpec.
- **E6.2** Criar registry versionado.
- **E6.3** Implementar coordinator e mission planner.
- **E6.4** Implementar model router e cost budgets.
- **E6.5** Implementar tool registry e adapters.
- **E6.6** Implementar handoff entre especialistas.
- **Aceite:** agentes executam apenas dentro do contrato, com contexto, custo e policy rastreáveis.

## EPIC E7 — Result & Evaluation

- **E7.1** Definir ResultDefinition e ResultRecord.
- **E7.2** Implementar Evidence Registry.
- **E7.3** Implementar evaluator independente.
- **E7.4** Implementar eval manifests, datasets e baseline.
- **E7.5** Implementar workflow de aprovação humana.
- **E7.6** Associar custos e métricas a resultados.
- **Aceite:** resultado só recebe status compatível com evidência e aprovação exigida.

## EPIC E8 — Integration Plane

- **E8.1** Criar ConnectorSpec e ConnectorRegistry.
- **E8.2** Implementar primeiro conjunto de adapters prioritários do inventário.
- **E8.3** Implementar sync cursor, conflict detection e retries.
- **E8.4** Expor tools via MCP/REST com policies.
- **E8.5** Implementar health state dos conectores.
- **Aceite:** integração tem fonte, escopo, health, política e histórico.

## EPIC E9 — Dashboard & Control Plane

- **E9.1** Criar shell de navegação e autenticação.
- **E9.2** Criar Overview com dados reais e freshness.
- **E9.3** Criar views de Projects, Customers e Operations.
- **E9.4** Criar Intelligence, Agents e Workflows.
- **E9.5** Criar Decisions, Approvals e Governance.
- **E9.6** Criar KPI definitions e charts/read models.
- **E9.7** Implementar deep links até fonte, evento e evidência.
- **Aceite:** cada métrica importante pode ser rastreada até os registros que a compõem.

## EPIC E10 — Observability & Reliability

- **E10.1** Implementar structured logs e correlation IDs.
- **E10.2** Implementar traces de agent/workflow/tool.
- **E10.3** Implementar métricas de custo e latência.
- **E10.4** Implementar incident registry.
- **E10.5** Implementar alertas, dead-letter e recovery.
- **E10.6** Criar dashboards de saúde e confiabilidade.
- **Aceite:** uma execução pode ser reconstruída de ponta a ponta e custos podem ser atribuídos.

## EPIC E11 — Learning & Asset Promotion

- **E11.1** Implementar episodic learning capture.
- **E11.2** Criar pipeline de candidate patterns.
- **E11.3** Criar Asset Registry.
- **E11.4** Implementar promoção com evidence + eval + owner.
- **E11.5** Implementar versioning, deprecation e reuse tracking.
- **Aceite:** capacidade reutilizável é promovida com rastreabilidade e pode ser medida em reuso.

---

# 20. Decision Register, Risks & Open Issues

## 20.1. Decisões confirmadas

| ID | Decisão | Status |
|---|---|---|
| D-001 | Napse Digital será o duplo digital integral da Napse | Confirmada |
| D-002 | Objeto integra empresa, organização, produção e inteligência | Confirmada |
| D-003 | Autonomia operacional é objetivo central | Confirmada |
| D-004 | Decisão operacional pode ser delegada dentro de política autorizada | Confirmada |
| D-005 | Autonomia é seletiva, gradual e caso a caso | Confirmada |
| D-006 | Unidade de avaliação da inteligência é resultado verificável | Confirmada |
| D-007 | Resultado relevante segue Human in the Loop conforme política | Confirmada |
| D-008 | Fundador/controlador mantém autoridade sobre a representação | Confirmada |
| D-009 | Permissões de alteração podem ser delegadas explicitamente | Confirmada |
| D-010 | Arquitetura híbrida: núcleo comum + contextos especializados | Confirmada |
| D-011 | Core combina identidade/fundamentos, representação, governança e coordenação | Confirmada |
| D-012 | Painel deve expor estado, dados, KPIs, projetos, clientes, erros, decisões e implementações | Confirmada |
| D-013 | A arquitetura não será reduzida a uma coleção de agentes | Confirmada |

## 20.2. Propostas técnicas derivadas

| ID | Proposta | Motivo |
|---|---|---|
| P-001 | Estado transacional relacional + event ledger append-only + projeções | Consistência com auditabilidade sem event sourcing total |
| P-002 | Monólito modular + workers inicialmente | Reduz complexidade de deploy e integração |
| P-003 | Postgres como candidato a fonte canônica relacional | Coerente com ativos históricos e modelo relacional |
| P-004 | Context packs reconstruíveis com provenance | Evita memória isolada e inconsistência |
| P-005 | Autonomia por ação/recurso/contexto | Implementa delegação seletiva com precisão |
| P-006 | KPI contracts com fórmula/fonte/freshness | Evita números decorativos ou sem procedência |
| P-007 | NAF como ativo candidato sujeito à auditoria | Preserva trabalho anterior sem declarar baseline aprovada |
| P-008 | Primeira fatia vertical end-to-end | Valida arquitetura com um resultado real |

## 20.3. Riscos iniciais

| ID | Risco | Consequência | Mitigação |
|---|---|---|---|
| R-01 | Modelo organizacional incompleto | Representação enganosa | Inventário por domínio, reconciliação e score de completude |
| R-02 | Dados desatualizados | Decisões sobre estado incorreto | Freshness, source ownership e alertas de sync |
| R-03 | Fontes contraditórias | Estado inconsistente | Registry de autoridade por atributo e resolução explícita |
| R-04 | Escrita indevida por agente | Corrupção de representação/operação | Grants, policy engine, approvals e event ledger |
| R-05 | Agente declara sucesso sem resultado | Falso estado operacional | Result contract e evaluator independente |
| R-06 | Custo de LLM cresce sem controle | Margem e caixa prejudicados | Model routing, budgets e custo por resultado |
| R-07 | Agente especialista vira faz-tudo | Falhas e baixa avaliabilidade | Contrato por responsabilidade e escopo limitado |
| R-08 | Acúmulo de abstrações sem uso | Complexidade e atraso | Construir somente contratos que atendem uma fatia verificável |
| R-09 | Dependência de ferramenta/provedor | Lock-in e interrupção | Adapters substituíveis e export de dados |
| R-10 | Prompt injection/contaminação | Ação ou memória incorreta | Trust levels, quarantine e evals adversariais |
| R-11 | Confundir UI/mock com realidade | Painel falso | State labels, source refs e integração real |
| R-12 | Base NAF histórica não refletir estado atual | Reuso inadequado | G0 técnico antes de decisão de arquitetura |
| R-13 | Excesso de HITL | Gargalo humano | Delegação progressiva por ação, com telemetria |
| R-14 | Autonomia excessiva | Alterações irreversíveis | Reversibilidade, limites e revogação imediata |
| R-15 | Promoção prematura de ativo | Padrões ruins replicados | Evidência repetida, owner, eval e aprovação |

## 20.4. Questões abertas que não bloqueiam o blueprint

1. Qual repositório e branch representam a baseline atual de engenharia em novembro de 2026?
2. O NAF será evoluído, extraído seletivamente ou substituído em parte?
3. Qual será a autoridade definitiva de cada registro externo (Notion, Linear, Git, financeiro etc.)?
4. Quais integrações serão conectadas primeiro de acordo com uso real?
5. Qual caso interno será o primeiro workflow completo de produção?
6. Qual stack de frontend/hosting permanece vigente?
7. Qual mecanismo de identidade/autenticação será usado no ambiente atual?
8. Quais domínios empresariais entram no primeiro recorte de dados?

Essas questões devem ser resolvidas por inventário, testes e decisões registradas, não por nova rodada conceitual ampla.

---

# 21. Critérios de sucesso

A Napse Digital só deve ser considerada um duplo digital funcional quando cumprir simultaneamente critérios de representação, operação, inteligência e controle.

## 21.1. Fidelidade da representação

- Entidades críticas têm IDs estáveis e relações explícitas.
- Cada fato/indicador tem fonte, timestamp e estado de confiabilidade.
- Projeções mostram sua versão/freshness.
- Divergências são detectadas e encaminhadas, não sobrescritas silenciosamente.
- O controlador consegue navegar do indicador à evidência de origem.

## 21.2. Capacidade operacional

- Processos críticos têm estado, owner, entrada, saída e critérios de conclusão.
- Missões e workflows podem ser retomados após falha.
- Toda alteração relevante tem evento e histórico.
- Integrações reportam saúde e falhas.
- O dashboard reflete o estado operacional real.

## 21.3. Capacidade de inteligência

- O sistema monta contexto adequado à missão.
- Agentes respeitam contratos, ferramentas, políticas e orçamento.
- A execução gera artefatos e evidências.
- A avaliação independente consegue reprovar resultados.
- Custo por resultado é medido.
- Mudanças de agente acionam evals pertinentes.

## 21.4. Governança

- Toda escrita tem principal identificado e autorização.
- Alterações da representação respeitam grants do controlador.
- Aprovações são registradas.
- Autonomia pode ser limitada ou revogada.
- Operações fora da policy falham de forma segura.

## 21.5. Acumulação de capacidades

- Aprendizado de execução gera memória organizada.
- Padrões repetidos podem ser formalizados em capacidades.
- Ativos possuem owner, versão, testes e evidência.
- Reuso em outros projetos é mensurável.
- Custo e tempo de uma entrega comparável tendem a cair sem deteriorar qualidade.

## 21.6. Métricas de sucesso do sistema

Metas numéricas devem ser definidas após baseline. Indicadores iniciais:

- cobertura de entidades críticas;
- freshness de dados por domínio;
- divergências abertas e idade média;
- percentual de operações rastreáveis;
- percentual de resultados com evidência;
- percentual de resultados aprovados;
- taxa de sucesso dos workflows;
- taxa de intervenção humana por classe de ação;
- custo por resultado aprovado;
- tempo humano por entrega;
- taxa de reutilização de capacidades;
- taxa de incidentes e violações de policy;
- tempo médio de aprovação;
- uptime e tempo de recuperação.

---

# 22. Glossário

| Termo | Definição neste projeto |
|---|---|
| Duplo digital | Representação computacional dinâmica da organização e de seu funcionamento |
| Core | Conjunto de contratos e serviços que conecta identidade, representação, governança e coordenação |
| Núcleo canônico | Estado autorizado e identidade compartilhada de entidades, relações, decisões, políticas e eventos |
| Projeção | Visão derivada do núcleo para leitura ou operação especializada |
| Context pack | Pacote de contexto com origem, confiança, versão e finalidade |
| Bounded context | Fronteira de domínio com linguagem, regras e responsabilidades específicas |
| Event ledger | Registro append-only dos acontecimentos e alterações relevantes |
| Principal | Pessoa, agente, worker ou integração com identidade própria |
| Grant | Delegação explícita de permissão delimitada |
| Policy | Regra que condiciona comportamento e autorização |
| Autonomia A0–A3 | Escala inicial de autonomia atribuída por ação e contexto |
| Mission | Unidade de trabalho com objetivo, escopo, gates, owner e resultado |
| Workflow definition | Definição versionada de processo executável |
| Workflow run | Instância concreta de um workflow |
| AgentSpec | Contrato de responsabilidade, contexto, ferramentas, memória, policy, autonomia e avaliação de um agente |
| Result contract | Definição do resultado esperado e de seus critérios de verificação |
| Evidence | Registro verificável que sustenta uma afirmação ou resultado |
| Approval | Decisão explícita de principal autorizado |
| Eval | Avaliação reprodutível que pode aprovar ou reprovar uma capacidade |
| Capability | Capacidade organizacional ou técnica de produzir determinado resultado |
| Capability asset | Capacidade promovida, versionada, mantida e reutilizável |
| Control plane | Interface e serviços para observar e controlar o sistema |
| System of record | Sistema responsável por manter o registro oficial de determinado dado |
| HITL | Human in the Loop: participação humana em etapas de decisão/aceite definidas por policy |

---

# 23. Fontes e limites da recuperação

## 23.1. Conversas e contexto persistente

Este documento incorpora decisões expressas nesta conversa em 26 de novembro de 2026 e contexto persistente sobre a direção técnica e empresarial da Napse. As decisões recentes sobre duplo digital, arquitetura híbrida, autoridade do controlador, autonomia seletiva, resultados verificáveis e dashboard foram tratadas como fonte prioritária.

## 23.2. Notion consultado

Página principal: [Napse Digital](https://friendly-scarer-f57.notion.site/Napse-Digital-37068944b1d180579907fd0aaafce04c)

Páginas consultadas, entre outras:

- [00 · Visão Geral](https://app.notion.com/p/37d68944b1d181c8bebaf36a04bc3fbf)
- [01 · Estratégia](https://app.notion.com/p/37d68944b1d181388705f1e6363384da)
- [02 · Operação](https://app.notion.com/p/37d68944b1d18141b77bd74c37565483)
- [03 · Produtos](https://app.notion.com/p/37d68944b1d181e59d1aed7e6422b3b1)
- [04 · Sistemas & Infraestrutura](https://app.notion.com/p/37d68944b1d18171aa07ccf0761ea895)
- [05 · Agentes & Workflows](https://app.notion.com/p/37d68944b1d181289292d1e220bbe6c4)
- [06 · Mercado & Vendas](https://app.notion.com/p/37d68944b1d1819292cbd9a6497d48b9)
- [07 · Conhecimento](https://app.notion.com/p/37d68944b1d181b3bf08f1a98e8e15e2)
- [08 · Marca & Conteúdo](https://app.notion.com/p/37d68944b1d1812f87abc852837b1006)
- [09 · Financeiro & Jurídico](https://app.notion.com/p/37d68944b1d18147a702f9494c4bf86b)
- [NAF — PRD](https://app.notion.com/p/37568944b1d1813d9a9eda43ce181a3a)
- [NAF — Especificação Técnica](https://app.notion.com/p/37568944b1d181508b25f774ccf7918a)
- [Tese da Napse](https://app.notion.com/p/37c68944b1d181c9aad8effddceb9fe2)
- [Arquitetura da Empresa](https://app.notion.com/p/37168944b1d180c893b5fa4a2c505f29)
- [Napse Core](https://app.notion.com/p/37168944b1d180d99d82df6cfd8bfb5e)
- [NOF](https://app.notion.com/p/37168944b1d180509b4de241c5dff382)
- [Arquitetura Técnica](https://app.notion.com/p/37368944b1d1814ba2b0c939a8da4ec0)
- [Governança](https://app.notion.com/p/37d68944b1d1812f88d6f0bdd23ab5c5)
- [Scorecards de Avaliação](https://app.notion.com/p/37c68944b1d181fe8a20de279fb33f1a)
- [Matriz de Autonomia](https://app.notion.com/p/37c68944b1d18115a6a8c233e8011b8e)
- [Matriz de Riscos](https://app.notion.com/p/37c68944b1d181fb9482d7e3e929284f)
- [Loops Operacionais](https://app.notion.com/p/37c68944b1d181bcae5ed14e3842d8b5)
- [Execução & Backlog](https://app.notion.com/p/37d68944b1d1817fbaf4ca015cb50fe3)
- [Roadmap Operacional — Strategy Assessment](https://app.notion.com/p/3a768944b1d1811cb5a8ea6868158844)
- [Second Brain](https://app.notion.com/p/8303375e955446da883f01f1f62c63ce)

**Limite:** algumas páginas vinculadas, incluindo Operating Model e Mapa de Ativos, não puderam ser recuperadas pelo identificador/URL disponível nesta execução. Seus nomes e papéis foram observados no índice, mas seus detalhes não foram presumidos.

## 23.3. GitHub consultado

Repositório: [Napse-Digital/Naf-Sdk](https://github.com/Napse-Digital/Naf-Sdk)

- Branch default observada: `codex/backend-cli-mcp-ci-memory`.
- Último push reportado pelos metadados recuperados: 9 de junho de 2026.
- Commit mais recente recuperado na consulta: `cd3abb489da94a2ed5843bbd1faf9be1ae690928`.
- Arquivos consultados: `README.md`, `pyproject.toml`, `.napse/progress.md`, `apps/api/README.md`, `packages/napse-core/README.md` e árvore recursiva do repositório.

**Limite:** a integração permitiu ler o snapshot, mas não executar testes, verificar ambientes locais, conferir deployments ou confirmar o estado da branch local do fundador. O conteúdo do repositório não deve ser considerado baseline de novembro de 2026 sem nova auditoria.

## 23.4. Encerramento

Este documento é a versão 0.1 do blueprint: suficientemente estruturado para orientar a auditoria técnica e o início da implementação, mas não substitui ADRs específicas, schemas finais, testes, verificação do estado atual do código ou aprovações do controlador.

A próxima execução de engenharia deve começar pelo Gate G0 e derivar contratos físicos e backlog técnico do modelo aqui definido. Não deve reiniciar a descoberta conceitual da Napse.

**Menos redescoberta. Mais consolidação, engenharia e materialização.**
