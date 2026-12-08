# Contexto de Produto — NAF

**Revisado em:** 2026-12-08  
**Fonte de verdade:** GitHub `Napse-Digital/Naf-Sdk` e documentação normativa versionada.

## 1. O que é

NAF (Napse Agent Framework) é a fundação técnica genérica da Napse para contratos de agentes/workflows, memória governada, skills, adapters e execução. Seu desenvolvimento começa pelo uso interno e pela composição de capacidades reutilizáveis. A existência do framework não significa que todos os tipos de agente, API, integrações ou produtos estejam prontos.

## 2. Para que existe

- Reutilizar contratos e mecanismos de agentes entre operações e produtos.
- Preservar memória, proveniência, contexto e evidências de execução.
- Permitir execução determinística e, quando justificado, execução com modelos.
- Controlar ferramentas, permissões, autonomia, custos e aprovações.
- Promover capacidades reutilizáveis somente depois de repetição e evidência.

## 3. Fronteiras

- NAF é o framework; NOF é a metodologia operacional.
- Napse Core é o processo/harness de construção em build time.
- Chavess é um toolkit opcional especializado em engenharia de software.
- Napse Digital Desktop é o control plane humano local.
- CortexOS é uma visão futura, fora do escopo implementado neste repositório.

Regra: **NOF especifica · Coordinator decide · NAF Runtime executa.**

## 4. Estado implementado em 2026-12-08

- F4.1 contratos/registry: integrado.
- F4.2 Context, Memory, Search, Policy, Audit e Tooling Skills: integradas.
- F4.3 RetrievalConfig (Task 3.1): integrado pela PR #13.
- F4.3 WorkflowCompiler pattern-driven (Task 3.2): integrado pela PR #14.
- F4.3 Tasks 3.3 e 3.4 ainda pendentes; F4.4 e F4.5 planejadas.
- Memória Postgres e migrations/RLS, Redis, Qdrant/Neo4j adapters e hybrid retrieval estão no código.
- API FastAPI é parcial; auth completa e API geral de escrita não estão implementadas.
- MCP possui descritores/paridade REST, mas binding real ao SDK/transportes está pendente.
- Não há router LLM geral/OpenRouter comprovadamente implementado no core.
- Langfuse está no Compose, mas não foi comprovada ingestão de traces do NAF.
- Evals existem parcialmente; runner geral que bloqueie todas as ativações ainda não foi comprovado.

Consulte `docs/architecture/NAF-TECHNICAL-SPEC-RECONCILED-2026-12-08.md` para o status por camada.

## 5. Modelo de execução

O Napse Digital é local-first/local-only para execução interna. Chamadas externas podem ser iniciadas a partir do ambiente local apenas quando configuradas e autorizadas. Não existe fallback silencioso de modelo local para cloud.

Codex e Claude Code são coding runtimes; Ollama e provedores externos são model providers. Chavess não é requisito para NAF nem runtime geral.

## 6. Regra econômica e de dados

- Determinístico/local primeiro.
- R$0 de infraestrutura e nenhum gasto/API por default.
- Qualquer uso externo pago exige aprovação explícita, limite de custo, política de egress e segredo fora do Git.
- Dado de cliente/PII/PHI não entra em providers sem finalidade, base autorizadora, contrato e controles.
- RLS é defesa no storage e não substitui autenticação/autorização da aplicação.

## 7. Fonte de execução

GitHub `Napse-Digital` é a fonte de verdade das especificações e do estado de implementação. GitHub Issues/Projects são o registro de tarefas. Linear está desativado. Notion antigo é arquivo histórico e não deve sobrepor o GitHub.
