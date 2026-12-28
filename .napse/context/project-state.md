# Estado do repositório — cache de implementação

**Snapshot verificado:** 2026-12-28  
**Repositório:** Napse-Digital/Naf-Sdk  
**Branch padrão:** codex/backend-cli-mcp-ci-memory  
**Commit-base observado:** 1ee068273e4f696f571895e0dad5f0b69109a735

## Propósito e status

Este repositório é um predecessor histórico do framework de agentes da Napse. Não é a baseline atual do NAF nem a autoridade para arquitetura, schemas ou runtime de agentes. A fundação técnica vigente está em Napse-Digital/napse-agent-framework; o lifecycle de engenharia está em Napse-Digital/ALDC.

## Conteúdo histórico preservado

- PR #34 foi integrada em 2026-12-28. Decisões, missões, policies, eval definitions, configuração e scripts antigos foram preservados em docs/legacy/napse-workspace/.
- Resumos de arquitetura/produto, mapas, grafos, context packs, tarefas antigas e memória de desenvolvimento foram igualmente arquivados fora de .napse/.
- A antiga PR #17 (task-intake preview integrado a um bridge com Desktop) foi encerrada sem merge em 2026-12-28. O fluxo de lifecycle/WorkUnits pertence ao ALDC; o código permanece na branch para recuperação seletiva, sem ser parte do NAF atual.
- O .napse atual contém somente README, project-state, sources, tasks locais e progress.

## Limite de reutilização

Antes de reutilizar qualquer código, contrato ou ideia, comparar com a implementação, os schemas e os testes do NAF atual e com os contratos/lifecycle do ALDC. Não copiar a arquitetura antiga inteira para os repositórios atuais.

## Limpeza de branches

- O workflow conservador `.github/workflows/branch-cleanup.yml` e o planner `tools/ci/branch_cleanup.py` foram integrados pela PR #28 e executaram com sucesso em `main`. A regra é fail-closed: só remove refs comprovadamente mergeadas em `main` ou totalmente contidas, sem PR/Issue aberta; preserva branch padrão, branch canônica, protegidas e commits únicos.
- O workflow monitora `main`, mas a branch padrão configurada no GitHub continua `codex/backend-cli-mcp-ci-memory`. A PR #34 de normalização do cache foi integrada nessa branch padrão, não em `main`, então não acionou o workflow. A branch da PR permanece no remoto.
- A flag nativa `delete_branch_on_merge` está desabilitada neste repositório; o mecanismo existente é o workflow local. Não criar automação duplicada nem alterar a branch padrão sem decisão explícita.

## Regra de continuidade

Este repositório só deve receber mudanças quando houver pedido explícito de manutenção histórica ou recuperação de um ativo específico. Não usar suas referências ao antigo Desktop, Cortex ou hierarquias como instruções de desenvolvimento atual.
