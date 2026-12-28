# Estado do repositório — cache de implementação

**Snapshot verificado:** 2026-12-28  
**Repositório:** Napse-Digital/Naf-Sdk  
**Branch padrão:** codex/backend-cli-mcp-ci-memory  
**Commit-base observado:** 4b2faf2462f859918a0bb46082109526c61fc7d4

## Propósito e status

Este repositório é um predecessor histórico do framework de agentes da Napse. Não é a baseline atual do NAF nem a autoridade para arquitetura, schemas ou runtime de agentes. A fundação técnica vigente está em Napse-Digital/napse-agent-framework; o lifecycle de engenharia está em Napse-Digital/ALDC.

## Conteúdo histórico preservado

- PR #34 foi integrada em 2026-12-28. Decisões, missões, policies, eval definitions, configuração e scripts antigos foram preservados em docs/legacy/napse-workspace/.
- Resumos de arquitetura/produto, mapas, grafos, context packs, tarefas antigas e memória de desenvolvimento foram igualmente arquivados fora de .napse/.
- A antiga PR #17 (task-intake preview integrado a um bridge com Desktop) foi encerrada sem merge em 2026-12-28. O fluxo de lifecycle/WorkUnits pertence ao ALDC; o código permanece na branch para recuperação seletiva, sem ser parte do NAF atual.
- O .napse atual contém somente README, project-state, sources, tasks locais e progress.

## Limite de reutilização

Antes de reutilizar qualquer código, contrato ou ideia, comparar com a implementação, os schemas e os testes do NAF atual e com os contratos/lifecycle do ALDC. Não copiar a arquitetura antiga inteira para os repositórios atuais.

## Regra de continuidade

Este repositório só deve receber mudanças quando houver pedido explícito de manutenção histórica ou recuperação de um ativo específico. Não usar suas referências ao antigo Desktop, Cortex ou hierarquias como instruções de desenvolvimento atual.
