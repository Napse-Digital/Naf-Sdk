# F0-control-plane-contracts-agenda

Responsabilidade: missão Codex para alinhar contratos/read models de agentes,
evals e agenda entre core, API, MCP, CLI e CI sem invadir o frontend.

## Escopo

- Expor contratos canônicos de agenda para a próxima tela `/agenda`.
- Reutilizar core como fonte de verdade de REST, MCP e CLI.
- Aplicar a coreografia de skills no processo de CI/CD via git.
- Registrar handoff para Claude e solicitar que Claude gere a próxima missão Codex.

## Fora de escopo

- SchedulerSkill.
- Persistência real de agenda.
- Auth real.
- Mudanças visuais no frontend.
