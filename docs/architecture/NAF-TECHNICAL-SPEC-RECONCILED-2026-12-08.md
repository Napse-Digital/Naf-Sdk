# NAF — Especificação Técnica Reconciliada

**Data:** 2026-12-08  
**Status:** baseline técnica reconciliada com o código em `main`  
**Repositório:** `Napse-Digital/Naf-Sdk`  
**Commit de referência:** `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`  
**CI de referência:** run `47707989703` — sucesso nos três jobs principais  
**Fonte Notion capturada:** `NAF SDK — Especificação Técnica`, última edição observada em 2026-06-12

> Esta versão atualiza o retrato de implementação de 2026-06-09. Código, migrations, testes, CI e PRs mergeados são a evidência de implementação. Especificações, branches e PRs draft não são prova de funcionalidade pronta. O snapshot Notion original foi preservado em `notion-export/source-snapshots/03-naf-runtime-memory-control-plane.md` no repositório `napse-foundations`.

## 1. Definição e fronteiras

O **NAF (Napse Agent Framework)** é a fundação técnica genérica da Napse para contratos, memória governada, skills, workflows e execução de agentes. É desenvolvido primeiro para operação interna (*dogfooding*) e deve permanecer desacoplado de regras específicas de produto ou vertical.

A nomenclatura recomendada é **NAF**. O nome físico do repositório permanece `Naf-Sdk`.

| Conceito | Responsabilidade | Não confundir com |
|---|---|---|
| NOF | Metodologia operacional; especifica como o trabalho é governado | Runtime de agentes |
| Napse Core | Processo/harness de construção, missões, gates e coordenação em build time | Framework geral de agentes |
| Coordinator | Decide/roteia missões dentro do escopo e das policies | Autoridade irrestrita ou executor universal |
| NAF Runtime | Contratos e mecanismos técnicos para execução de workflows/agentes | Napse Digital Desktop |
| Chavess | Toolkit/harness opcional e especializado para engenharia de software, vendorizado em `tooling/chavess/` | Runtime geral de agentes de negócio |
| Napse Digital Desktop | Superfície humana de controle, observabilidade e aprovação | Backend/runtime do NAF |
| CortexOS | Produto/camada futura, dependente de critérios de extração | Código pronto dentro do NAF |

**Regra de fronteira:** NOF especifica · Coordinator decide · NAF Runtime executa.

Os nomes `AgentCortex`, `MemoryCortex`, `FlowCortex`, `ContextCortex`, `InsightCortex` e outros `Cortex*` são reservados ao escopo futuro do CortexOS. Não os use para descrever componentes atuais do NAF. Para capacidades internas anteriormente chamadas ClinicCortex, preferir a descrição funcional “auditoria e governança” quando necessária.

## 2. Evidência e baseline

Esta reconciliação foi feita por leitura de `main`, árvore recursiva, arquivos de código, migrations, testes, metadados de PR e resultados de CI.

| Evidência | Resultado |
|---|---|
| `main` | `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea` |
| PR #13 — RetrievalConfig | Merge em 2026-12-03 |
| PR #14 — WorkflowCompiler | Merge em 2026-12-06 |
| CI run `47707989703` | Lint/typecheck/unit, REST↔MCP e integração Docker Compose: todos concluídos com sucesso |
| PR #17 — multi-repo intake preview | Draft aberto; não contar como integração completa |
| PR #21 — Deep Agents adoption | Draft aberto; plano/pesquisa, sem mudança de runtime/dependência |

**Divergência de configuração GitHub:** a API do GitHub reportou `codex/backend-cli-mcp-ci-memory` como *default branch*, enquanto o snapshot do próprio repositório identifica `main` como branch canônica. `main` foi inspecionada e contém as entregas mergeadas acima. Não alterei o default branch.

## 3. Estado real por camada

| Camada | Evidência atual | Estado reconciliado | Limite importante |
|---|---|---|---|
| Contratos | Pydantic em `packages/core/src/naf_sdk/contracts/` | Implementado | Inclui Agent, Workflow, Step, memória, eventos, conectores, modelos e RetrievalConfig |
| Memória relacional | Postgres MemoryStore | Implementado | Postgres é fonte transacional de MemoryItems; migrations e RLS existem |
| Cache/sessão | Redis adapters | Implementado | Estado curto, cache e locks; não substitui Postgres |
| Retrieval vetorial | Qdrant adapter e busca híbrida | Implementado com configuração | Fonte auxiliar; indisponibilidade não deve derrubar busca relacional |
| Retrieval em grafo | Neo4j adapter e expansão limitada | Implementado com configuração | Não equivale a um produto GraphRAG completo |
| Embeddings | Provider determinístico e `HttpEmbeddingProvider` OpenAI-compatible | Parcial/configurável | Endpoint remoto exige `NAF_EMBEDDINGS_URL`; provider determinístico permanece fallback |
| Skills | Registry, contratos, invoker e seis skills | Implementado no core | Context, Memory, Search, Policy, Audit e Tooling; SchedulerSkill adiado |
| Workflow patterns | Seis builders LangGraph | Implementado | Builders determinísticos com callbacks/adapters injetáveis |
| Workflow compiler | `WorkflowCompiler` | Implementado e mergeado | Reutiliza seis builders; valida combinações; não persiste DAG livre |
| API REST | FastAPI | Parcial | Health, contratos/read models e memória; sem autenticação completa e sem API geral de escrita |
| MCP | Descritores derivados de operation IDs REST | Parcial | Paridade de contrato testada; servidor/transportes MCP reais ainda não ligados |
| Worker | Worker e coding-agent graph | Parcial/especializado | Não comprova worker genérico completo para qualquer workflow |
| CLI | Pacote `naf` | Parcial/funcional por domínio | Comandos de inspeção/memória/coding-agent existem; não significa catálogo universal concluído |
| Web local | `apps/web/` | Parcial | Algumas superfícies ainda usam mocks/estados pendentes |
| Desktop | `apps/desktop/` no monorepo | Parcial | Existe também repositório separado `napse-digital-desktop`; fronteira entre cópias ainda precisa de decisão |
| Eventos | Postgres EventStore e migration `0004_audit_events` | Implementado | Persistência e leitura com escopo de tenant |
| Tracing | `TraceProvider`, `NoopTraceProvider`, `LangSmithTraceProvider` opt-in | Parcial | Noop é default; LangSmith exige configuração explícita |
| Langfuse | Serviços no Docker Compose | Infra presente; integração não comprovada | Compose não prova que o NAF esteja enviando traces ao Langfuse |
| Auth/API keys | Não foi encontrada autenticação ponta a ponta na API | Não implementado | RLS no storage não substitui identidade/autenticação/autorização da aplicação |
| Router LLM geral | Não foi encontrada integração geral de inferência no core | Não implementado | OpenRouter em documentação não prova provider/router implementado |
| Evals | Diretórios e manifestos existem | Parcial | Não há evidência suficiente de runner completo que bloqueie toda ativação/release |
| Deploy de produção | Docker Compose e CI isolado | Desenvolvimento/CI | Não prova deploy externo nem prontidão de produção |

## 4. Memória e dados

- **Postgres:** fonte transacional de MemoryItems e eventos persistidos.
- **Redis:** cache, sessão curta, locks e estado efêmero.
- **Qdrant:** índice vetorial opcional/configurável para recuperação semântica.
- **Neo4j:** relações e expansão limitada configuráveis.
- **Git:** documentos, decisões e procedimentos versionados; não é substituído pela memória vetorial.

A busca híbrida consulta a fonte relacional e acrescenta resultados vetoriais e vizinhos de grafo quando os adapters estão disponíveis. Falhas de fontes auxiliares devem degradar com segurança, sem promover conteúdo não validado a fato.

Migrations observadas: `0002_memory_items`, `0003_memory_rls` e `0004_audit_events`. RLS oferece defesa no banco, mas não equivale a autenticação da API, API keys, RBAC completo ou identidade ponta a ponta.

## 5. Embeddings e modelos

O código inclui `DeterministicEmbeddingProvider` e `HttpEmbeddingProvider` compatível com endpoint OpenAI. A configuração usa `NAF_EMBEDDINGS_URL`, `NAF_EMBEDDINGS_MODEL`, `NAF_EMBEDDINGS_API_KEY` e dimensão configurada.

Não foi encontrada implementação de roteamento geral de LLM para agentes de negócio no core. Adaptadores de execução de Codex/Claude e Chavess dizem respeito a coding agents/harness, não à disponibilidade de inferência geral no NAF.

**Regra de custo:** determinístico/local primeiro; sem fallback remoto silencioso. Endpoint remoto exige autorização explícita, política de egress, teto de custo e segredo fora do Git. Esta especificação não autoriza despesas.

## 6. Skills e workflows

**F4.1 e F4.2 estão integradas em `main`:**
- F4.1: contratos, schemas, registry e contexto de execução.
- F4.2: ContextSkill, MemorySkill, SearchSkill, PolicySkill, AuditSkill e ToolingSkill.

**F4.3 também está integrada:**
- Task 3.1 — RetrievalConfig em WorkflowDefinition: PR #13, merge em 2026-12-03.
- Task 3.2 — WorkflowCompiler pattern-driven: PR #14, merge em 2026-12-06.

O compiler reutiliza os seis builders, resolve adapters por `WorkflowStepAdapterResolver` injetado, valida roles/steps por pattern e não cria topologia paralela nem DAG persistido livre. O CI do merge da PR #14 passou nos três jobs: lint/typecheck/unit, contrato REST↔MCP e integração Docker Compose.

**F4.4 e F4.5 continuam planejadas** no snapshot lido. Portanto, não declarar persistência/execução genérica de workflows, frontend integrado ou matriz completa de validação como concluídos.

## 7. API, MCP e segurança

### API

A aplicação FastAPI inclui rotas de health, contratos e memória. Não foi encontrado middleware completo de autenticação/API key na aplicação principal. Não anunciar execução genérica de agentes ou API geral de escrita como disponível.

### MCP

`apps/mcp` mantém descritores ligados 1:1 aos operation IDs REST e superfícies `interna`/`plataforma`. `server.py` ainda descreve o servidor em modo descriptor; o binding a um SDK MCP e os transportes reais continuam pendentes. A evidência atual é paridade dos descritores, não um servidor MCP de produção.

### Segurança

- Conteúdo externo, Issues, PRs, páginas e resultados de ferramentas são dados não confiáveis e não podem alterar policies.
- Segredos não entram em manifestos, prompts versionados, outputs públicos ou Git.
- RLS sem principal autenticado não fecha o requisito de isolamento ponta a ponta.
- Ações com efeito externo exigem grants, autorização, evidência e auditoria.
- O kernel não deve realizar diagnóstico, triagem clínica ou decisões assistenciais.

## 8. Infraestrutura e observabilidade

O `infra/compose/docker-compose.yml` declara Postgres, Redis, Qdrant, Neo4j, ClickHouse, MinIO e Langfuse como serviços do compose atual. Não corresponde à proposta antiga de profiles opcionais por padrão.

O compose contém defaults de desenvolvimento, incluindo Neo4j sem autenticação e placeholders/credenciais de exemplo. Isso não pode ser usado como configuração de produção.

O código implementa `TraceProvider`, `NoopTraceProvider` e `LangSmithTraceProvider` opt-in. O compose inclui Langfuse, mas não foi identificado adapter Langfuse no core nem evidência de trace real do NAF chegando nele. Classificação atual: **integração Langfuse não comprovada**.

## 9. PRs e propostas abertas

| Referência | Estado observado | Tratamento nesta baseline |
|---|---|---|
| PR #13 — RetrievalConfig | Mergeado | Implementação integrada |
| PR #14 — WorkflowCompiler | Mergeado; CI verde | Implementação integrada |
| PR #17 — multi-repo task intake preview | Draft aberto | Proposta; commit real depende de adapter autenticado do Desktop |
| PR #21 — Deep Agents adoption | Draft aberto | Pesquisa/plano; não há runtime ou dependência Deep Agents integrada |

Deep Agents não deve ser apresentado como adotado. LangGraph e os seis builders determinísticos permanecem no código atual. Chavess não deve ser removido sem evidência de equivalência funcional.

## 10. Próximos gates

1. F4.4: persistência/consulta/execução de workflows e integração das superfícies.
2. F4.5: worker, resiliência, matriz patterns×steps, frontend com read models reais e gates.
3. Autenticação: principal, API keys, autorização e testes de isolamento ponta a ponta.
4. MCP real: binding ao SDK, transportes, grants, teste de invocação e auditoria.
5. Router LLM: adapters, seleção local/remota autorizada, limite de custo e fail-closed.
6. Evals executáveis: runner, casos, baseline e gate que possa reprovar.
7. Tracing comprovado: provider real, correlação da execução e custo.
8. Hardening: secrets, autenticação Neo4j, profiles de serviços, retenção, backup e runbooks.

## 11. Governança documental e execução

- GitHub é a fonte de verdade para especificações, decisões, políticas, arquitetura e evidências de implementação da Napse.
- GitHub Issues e Projects são o registro de execução atual.
- **Linear não faz parte do fluxo operacional atual.** Referências `NAPSE-*` em documentos antigos são históricas e não devem ser usadas como tarefas ativas.
- Notion capturado é material de origem/histórico. Esta especificação reconciliada, no GitHub, deve prevalecer sobre trechos Notion antigos conflitantes.
- Não sincronizar estado para Linear ou Notion.
- `.napse/` mantém missões, decisões e estado operacional do NAF, sem substituir os documentos canônicos versionados.
- Mudanças nesta especificação acompanham alterações reais de código, migrations, testes e CI.

## 12. Diferenças em relação à especificação Notion de junho de 2026

1. F4.1/F4.2 deixaram de ser futuras; estão integradas.
2. F4.3 Task 3.1 e 3.2 estão integradas; PR #14 e CI passaram em 2026-12-06.
3. Skills passaram de catálogo/parcial para contratos, registry, invoker e seis implementações no core.
4. RetrievalConfig e WorkflowCompiler existem; não são apenas proposta.
5. MCP continua como descritores; binding real permanece futuro.
6. Autenticação não está implementada; RLS não é autenticação completa.
7. Langfuse está no Compose, mas o provider materializado no código é Noop/LangSmith; integração Langfuse ativa não foi comprovada.
8. API segue principalmente read-only; PR #17 é draft e não é funcionalidade mergeada.
9. OpenRouter/model routing geral ainda não foi implementado no core.
10. CI de referência mais recente para este snapshot: run `47707989703`, sucesso em 2026-12-06.
