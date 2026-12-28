# Handoff de implementação

**Snapshot:** 2026-12-28  
**Commit-base observado:** 1ee068273e4f696f571895e0dad5f0b69109a735

- PR #34 foi integrada; migração do workspace histórico preservada em docs/legacy/napse-workspace/.
- .napse/ foi reduzido ao padrão comum: README, project-state, sources, tasks/README e progress. Não há diretório memory/ nem Changes no cache.
- PR #17 foi encerrada sem merge: preview/commit de tarefas com dependência do antigo Desktop não é parte do NAF atual; o lifecycle pertence ao ALDC.
- O NAF atual está em Napse-Digital/napse-agent-framework. ALDC mantém registro e lifecycle de engenharia.
- O workflow conservador `.github/workflows/branch-cleanup.yml` / `tools/ci/branch_cleanup.py` (PR #28) está ativo em `main`; ele só processa merges/refs relativos a `main` e preserva branches com commits exclusivos ou referências abertas. A branch padrão do GitHub continua `codex/backend-cli-mcp-ci-memory`, e a PR #34 foi integrada nela, portanto a automação não foi acionada para essa branch. `delete_branch_on_merge` nativo permanece false; não duplicar a política.

**Continuidade:** trabalhar aqui apenas por pedido explícito para manutenção histórica ou recuperação seletiva de ativos.
