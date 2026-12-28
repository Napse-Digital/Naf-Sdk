# Handoff de implementação

**Snapshot:** 2026-12-28  
**Commit-base observado:** 4b2faf2462f859918a0bb46082109526c61fc7d4

- PR #34 foi integrada; migração do workspace histórico preservada em docs/legacy/napse-workspace/.
- .napse/ foi reduzido ao padrão comum: README, project-state, sources, tasks/README e progress. Não há diretório memory/ nem Changes no cache.
- PR #17 foi encerrada sem merge: preview/commit de tarefas com dependência do antigo Desktop não é parte do NAF atual; o lifecycle pertence ao ALDC.
- O NAF atual está em Napse-Digital/napse-agent-framework. ALDC mantém registro e lifecycle de engenharia.
- A automação de limpeza de branches deste repositório permanece distinta; a configuração padrão atual não habilita delete_branch_on_merge e a integração GitHub deste trabalho não expõe delete-ref.

**Continuidade:** trabalhar aqui apenas por pedido explícito para manutenção histórica ou recuperação seletiva de ativos.
