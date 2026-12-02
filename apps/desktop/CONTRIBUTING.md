# Contribuição

1. Leia `SPEC.md` e `AGENTS.md`.
2. Abra uma tarefa com critérios de aceite antes de executar trabalho significativo.
3. Use branch/worktree isolada associada à tarefa.
4. Inclua teste para cada regra de negócio alterada.
5. Atualize documentação da tela afetada e o changelog de implementação.
6. Faça commits pequenos e descritivos; não reescreva histórico compartilhado sem coordenação.
7. Não inclua tokens, chaves, dados reais de clientes ou logs sensíveis.
8. Pull Requests devem conter motivação, escopo, FR/BR/AC, testes, riscos, screenshots quando UI mudar e evidências.

## Pull Request checklist

- [ ] FR/BR/AC rastreados.
- [ ] Typecheck e testes executados.
- [ ] Segurança IPC/filesystem/providers/MCP avaliada.
- [ ] `git diff` revisado.
- [ ] Tela documentada e estados vazios/erro/offline tratados.
- [ ] Nenhum segredo ou dado de cliente foi incluído.
- [ ] Limitações e testes não executados informados.
