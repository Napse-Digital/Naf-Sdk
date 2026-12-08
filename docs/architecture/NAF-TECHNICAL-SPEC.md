# NAF SDK — Especificação Técnica

**Atualizado:** 2026-12-08  
**Repositório:** Napse-Digital/Naf-Sdk  
**Baseline consultado:** main em c26d395579c814d609d7d05a0549fb30c946b4e0

## 1. Objetivo e fronteiras

NAF é o framework geral de agentes da Napse. Fornece contratos, identidade, memória, skills, workflows, execução, governança e avaliação reutilizáveis entre domínios.

| Sistema | Responsabilidade |
|---|---|
| NOF | Método operacional e governança do trabalho |
| Coordinator | Planejamento e coordenação de missões sob policy e grants |
| NAF SDK | Contratos, memória, skills, workflows e runtime técnico |
| Napse Core | Harness, missões, gates e capacidades de engenharia build-time |
| Deep Agents | Harness adotado para fluxos agentic multi-etapas; integração ainda pendente |
| LangGraph | Runtime dos seis padrões determinísticos de workflow |
| Chavess | Harness opcional, especializado em engenharia de software |
| Napse Digital Desktop | Control plane local; código integrado em apps/desktop |
| CortexOS | Produto/camada futura, fora do escopo implementado deste repositório |

Regra: NOF especifica; Coordinator coordena dentro das policies; NAF Runtime executa.

## 2. Modelo de execução

Napse Digital é local-only. Desktop, Web local, API, workers, agentes, runtimes de coding, persistência e histórico são executados na máquina do usuário. Não existe execução hospedada de missões Napse.

Local-only não significa offline-only. O processo local pode chamar serviços externos quando o usuário configurar e autorizar. Providers externos, GitHub e ferramentas remotas são egress de saída, não execução remota da plataforma.

- Ollama é acessado por API local.
- OpenRouter, Anthropic/Claude, OpenAI e integrações compatíveis são conexões externas opcionais.
- Codex e Claude Code são runtimes locais de coding agents, não modelos.
- Nenhum fallback local→cloud pode ocorrer silenciosamente.
- Serviços locais devem escutar em loopback; LAN/WAN não é habilitado implicitamente.
- Credenciais devem ficar fora do Git, em armazenamento protegido pelo SO quando suportado.

## 3. Layout do monorepo

| Caminho | Responsabilidade |
|---|---|
| packages/core | Contratos, runtime LangGraph, memória, observabilidade e SDK Skills |
| packages/cli | CLI NAF para desenvolvimento, diagnóstico e CI |
| packages/connectors | Registry e adapters genéricos |
| packages/shared | Tipos e utilitários compartilhados |
| packages/napse-core | Harness e integrações build-time, incluindo adapter opcional Chavess |
| apps/api | FastAPI local e contratos REST |
| apps/mcp | Descritores MCP derivados dos operation IDs REST |
| apps/worker | Execução worker atual, incluindo grafo coding-agent |
| apps/web | UI Web local |
| apps/desktop | Aplicação Electron local integrada ao monorepo |
| tooling/chavess | Fonte vendorizada e pinada do harness opcional de engenharia |
| .napse | Missões, decisões, avaliações, progresso e contexto operacional versionado |

## 4. Estado técnico verificado

| Área | Presente no código | Limite atual |
|---|---|---|
| Contratos | Modelos Pydantic para agentes, workflows, steps, memória, eventos, connectors e retrieval | Não equivalem a todos os fluxos de produto implementados |
| Memória relacional | Postgres MemoryStore e migrations, incluindo RLS | RLS não substitui autenticação/autorização de aplicação |
| Estado curto | Adapters Redis para cache/sessão | Não é a autoridade dos MemoryItems duráveis |
| Recuperação vetorial | Adapter Qdrant e integração de busca híbrida | Não afirmar cobertura universal ou autonomia operacional sem validação |
| Recuperação em grafo | Adapter Neo4j e expansão limitada | Não equivale, por si só, a um produto GraphRAG completo |
| Embeddings | Provider determinístico e provider HTTP configurável | Egress externo requer configuração e autorização |
| SDK Skills | Context, Memory, Search, Policy, Audit e Tooling | SchedulerSkill não faz parte do conjunto implementado |
| Workflow patterns | Seis builders LangGraph determinísticos | A topologia pertence aos builders |
| WorkflowCompiler | Compiler tipado com adapters injetados, reutilizando os seis builders | F4.3 Task 3.2 ainda exige validação de aceite; lifecycle e DI determinístico seguem pendentes |
| API REST | FastAPI com rotas de health, contratos e memória | Não presumir autenticação ponta a ponta nem API geral de execução de agentes |
| MCP | Descritores e mapeamento para operation IDs REST | Binding real do SDK MCP e transporte ainda pendentes |
| Worker | Grafo de coding-agent com memória configurável | Não é ainda um executor geral de WorkflowRun/WorkflowStepRun |
| Observabilidade | Providers Noop e LangSmith; serviços Langfuse aparecem no Compose | A ingestão end-to-end de traces no Langfuse ainda precisa de evidência |
| Desktop | Shell Electron, serviços locais e base de workspace/Git/Todo/settings | Chat, sessão de agentes, OAuth/PR writes, review, aprovações e runtime completo não devem ser considerados entregues |
| Chavess | Vendor e adapter opcional de engenharia | Retirada exige equivalência por capacidade e regressão |
| Deep Agents | ADR-0009 aceita e especificação de migração versionada | Dependências, adapter, sandbox e runtime integrado permanecem trabalho pendente |

## 5. Memória e retrieval

- PostgreSQL mantém MemoryItems como base relacional durável e aplica RLS nas tabelas/migrações correspondentes.
- Redis suporta estado efêmero, locks e cache.
- Qdrant fornece armazenamento vetorial.
- Neo4j fornece relações e expansão de grafo limitada.
- O caminho preferido é a factory/adapters e busca híbrida já existentes. Não criar pipeline paralelo.
- O workflow declara IDs lógicos de fontes e configuração validada; endpoints, credenciais e clients são resolvidos por adapters injetados em runtime.
- Trust, tenant e freshness são propriedades governadas; filtros fornecidos pelo workflow não podem removê-las.

## 6. Skills e workflows

As seis SDK Skills são Context, Memory, Search, Policy, Audit e Tooling. Elas não são intercambiáveis com capacidades build-time do Napse Core ou instruções de harness.

Os seis patterns LangGraph suportados são:

1. classify_and_act
2. fanout_and_synthesize
3. adversarial_verification
4. generate_and_filter
5. tournament
6. loop_until_done

WorkflowCompiler verifica step IDs, roles, rotas e resolução de adapters; então delega ao builder correspondente. Não persiste um DAG livre de nós/arestas. O trabalho F4.3 ainda inclui lifecycle durável de WorkflowRun/WorkflowStepRun e fixtures/DI determinísticos.

## 7. Adoção de Deep Agents

A ADR-0009 autoriza Deep Agents como harness padrão para fluxos agentic de múltiplas etapas. A decisão não substitui o runtime LangGraph determinístico nem transfere governança para o framework.

NAF permanece proprietário de identidade, tenant, contratos de domínio, policy, aprovação, memória durável, auditoria, evals e economia por resultado. Deep Agents fornece o harness. LangGraph permanece a base de execução. O adapter deve isolar tipos específicos do framework, manter o ambiente local, desabilitar host shell até haver sandbox seguro e mapear interrupts para o fluxo de aprovação NAF.

Chavess só pode ser retirado capacidade por capacidade, após equivalência funcional e regressão comprovadas. A primeira validação deve incluir uma capacidade de negócio que não seja desenvolvimento de software.

## 8. GitHub e governança

- GitHub Issues e Project #1 organizam trabalho e coordenação entre repositórios.
- Uma Issue deve definir objetivo, escopo, critérios de aceite, riscos, dependências e gates.
- Uma task usa branch/worktree isolada e PR direcionado a main.
- main é a branch canônica; não use a configuração divergente de default branch como base automática.
- Não considerar uma PR draft como funcionalidade integrada.
- Atualize .napse/progress.md e .napse/context/sources.yaml ao encerrar trabalho, sem registrar testes ou ações não executadas.

## 9. Próximos incrementos técnicos

1. Concluir F4.3: validação do WorkflowCompiler, lifecycle de WorkflowRun/WorkflowStepRun e DI/fixtures determinísticos.
2. Executar F4.4: persistência e superfícies API/MCP/CLI compatíveis com os contratos aprovados.
3. Executar F4.5: Worker, validação integrada dos padrões, resiliência e gates de qualidade.
4. Evoluir Deep Agents sob M0.15: runtime contract, dependências pinadas, adapter, memory/policy/approval/audit integration, sandbox e piloto.
5. Completar Desktop somente através de integrações reais com NAF; telas ou contratos isolados não contam como entrega.

## 10. Critério de mudança de status

Marcar um módulo como implementado somente quando houver código executável, integração real, testes relevantes, documentação atualizada e evidência de CI/local com ambiente e resultado identificados. Uma especificação, PR draft, mock, fixture ou health check isolado não prova uma capacidade de ponta a ponta.