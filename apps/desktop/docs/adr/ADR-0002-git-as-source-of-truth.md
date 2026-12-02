# ADR-0002 — Git como fonte de verdade dos registros versionáveis

**Status:** Accepted  
**Decisão:** Git é a fonte canônica do Todo e dos registros organizacionais versionáveis.

## Contexto

Fundador escolheu Git como fonte de verdade em vez de banco local ou SaaS task manager. Tarefas precisam ser legíveis, portáveis, versionadas e acessíveis a coding agents.

## Decisão

Persistir tasks como Markdown + YAML em `.napse/tasks/`. Estender padrão para projects, missions, decisions, policies e workflows. Estado/índices locais podem ser cache reconstruível, nunca única cópia.

## Consequências

- Git diff e commit são parte da experiência do Todo.
- Concorrência exige worktrees/branches/merge conflict handling.
- O app não faz commit/push silenciosamente.
- Dados sensíveis/secrets não devem entrar em Git.
- Um futuro banco de leitura não altera autoridade Git.
