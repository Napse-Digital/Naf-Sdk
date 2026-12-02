# ADR-0001 — Electron como plataforma desktop

**Status:** Accepted  
**Decisão:** Napse Digital será uma aplicação desktop Electron.

## Contexto

O duplo digital precisa acessar repositórios Git locais, processos/agentes de código, terminal, modelos locais e ferramentas MCP. A UI deve reunir Todo, observabilidade de agentes, PR review e controle organizacional.

## Decisão

Adotar Electron com React e TypeScript. Main process mantém acesso privilegiado; Preload expõe API específica; Renderer é isolado.

## Consequências

- Distribuição desktop Windows/macOS/Linux.
- Acesso a filesystem/processos/Git via APIs do Main.
- Exige rigor de IPC/security e atualizações Electron.
- Não transformar Renderer em ambiente privilegiado.
