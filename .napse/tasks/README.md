# .napse/tasks/

Arquivos de task **locais**, espelhando 1:1 issues do Linear. Cada task vira `<LINEAR-ID>.md` aqui.

Cada task liga:

- Linear issue.
- Missão local (`.napse/missions/`).
- Branch git e worktree.
- Commits.
- Gates aplicados e artefatos gerados.

**Regra de lock**: um único escritor por task. Antes de editar, o agente cria `.napse/locks/<TASK-ID>.lock` com PID + timestamp. Bloqueia se outro lock estiver ativo.
