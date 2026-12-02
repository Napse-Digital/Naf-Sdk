# ADR-0005 — Produtos existentes como referências, não dependências

**Status:** Accepted  
**Decisão:** Linear, AiderDesk, Daintree e GitButler são referências para padrões específicos; não são a base obrigatória do Napse Digital.

## Contexto

A pesquisa anterior identificou soluções que já resolvem partes do problema: ergonomia de Todo (Linear), execução com modelos locais e sessões/diffs (AiderDesk), fleet/worktrees/review hub (Daintree) e representação avançada de branches (GitButler). O produto necessário integra essas capacidades com o duplo digital integral da organização, Git como fonte canônica e governança por ação.

## Decisão

Construir a aplicação Napse Digital em Electron. Reutilizar conceitos e padrões observáveis; só reutilizar código/dependências de terceiros após G0, revisão de licença, segurança, arquitetura, manutenção e compatibilidade.

## Consequências

- Não criar fork obrigatório nem acoplar o core a um produto externo.
- Aderir a experiência compacta do Linear sem copiar identidade visual.
- Estudar AiderDesk/Daintree/GitButler para módulos especializados.
- Manter o Core, Git storage, policies e model/provider adapters próprios e substituíveis.
