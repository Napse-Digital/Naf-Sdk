# UI-11-BRANCHES-WORKTREES — Branches / Worktrees

**Rota:** `/repositories/:id/branches`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Mostrar e gerenciar linhas de trabalho paralelas, especialmente para agentes.

## 2. Layout e hierarquia visual

Branch list; ahead/behind; merge base; worktree list; task/agent link; dirty status; last commit; compare actions.

## 3. Dados e origem

Branch, Worktree, Commit, Task, AgentRun, PullRequest.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Criar branch/worktree; associar tarefa; inspecionar; abrir no editor/terminal; remover worktree; comparar/merge (com aprovação).

## 5. Regras de negócio específicas

Agentes de código usam worktree isolada; não permitir múltiplos escritores no mesmo diretório. Delete/remove exige verificar dirty state.

## 6. Estados da tela

Branch inexistente/desatualizada: refresh. Worktree ocupada: bloquear remoção e informar processo.

## 7. Eventos e telemetria

git.branch_created/deleted; worktree.created/removed/locked; task.linked.

## 8. Permissões e segurança

Write scope por repo/branch. Merge exige grant separado.

## 9. Critérios de aceite

AC-BRANCH-01: agente e tarefa apontam para worktree correta. AC-BRANCH-02: remoção de worktree dirty bloqueada sem confirmação explícita.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
