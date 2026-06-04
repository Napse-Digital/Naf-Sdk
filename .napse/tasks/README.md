# .napse/tasks/

Arquivos de task **locais**, espelhando 1:1 issues do Linear. Cada task vira `<LINEAR-ID>.md` aqui.

Cada task liga:

- Linear issue.
- Missão local (`.napse/missions/`).
- Branch git e worktree.
- Commits.
- Gates aplicados e artefatos gerados.

**Regra de lock**: um único escritor por task. Antes de editar, o agente cria `.napse/locks/<TASK-ID>.lock` com PID + timestamp. Bloqueia se outro lock estiver ativo.

**Regra de encerramento**: toda task e toda sessão terminam com cache checkpoint.
Atualizar no mínimo `.napse/progress.md` e `.napse/context/sources.yaml`; quando
houver decisão ou aprendizado durável, atualizar também memória e contextos.

**Regra de agente**: nenhuma task pode ativar ou liberar um agente sem manifesto,
casos, baseline e resultado PASS próprios registrados em `.napse/evals/`.
