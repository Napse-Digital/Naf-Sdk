# Git e GitHub

## Git como fonte canônica

A decisão do fundador define Git como fonte de verdade do Todo e dos registros organizacionais versionáveis. Tasks são Markdown com frontmatter YAML em `.napse/tasks/`. Projetos, missões, decisões, policies, workflows e agentes terão schemas/paths próprios.

O working tree é a versão local ativa; commits registram versões duráveis. O app não commita/pusha automaticamente no padrão. A UI deve distinguir dirty, staged, committed, ahead, behind, conflict e remote unavailable.

## Workspace organizacional e code repos

Não obrigar código-fonte e registros organizacionais a viverem no mesmo repo. O Organizational Repository contém o diretório `.napse/`; code repositories são conectados separadamente e vinculados por refs.

## Concorrência

- Um writer por worktree.
- Um agent run por task pode criar branch/worktree isolada.
- Writes usam compare/hash e troca atômica do arquivo.
- Conflito é apresentado, não resolvido silenciosamente.
- Merge é uma operação diferente de review e de aprovação.

## GitHub

Preferir GitHub App para permissões finas por repositório. Para desktop, usar Device Flow: mostrar user code/verification URI, abrir browser e fazer polling no intervalo informado; tratar `authorization_pending`, `slow_down`, `expired_token` e `access_denied`. Usar `offline_access` se a App registration habilitar tokens expiráveis; guardar access/refresh tokens no vault e tratar refresh/revogação. O GitHub documenta Device Flow para aplicações desktop; ele usa Client ID e evita client secret no token exchange. Authorization Code + PKCE S256/loopback pode ser alternativa. Nunca distribuir a private key da GitHub App. Pedir permissões mínimas e selecionar repositórios explicitamente.

### Read capabilities

Profile, repos, branches, commits, Issues, PRs, file patches, review comments/threads, checks e workflow status.

### Write capabilities

Create branch, create/update Issue, add comments, request review, submit review e merge. Cada uma exige grant/action scope. Merge e force operations são restritos por padrão.

## Review workflow

1. Buscar PR e registrar base/head SHA.
2. Baixar patch e checks.
3. Associar task/mission e critérios.
4. Preparar ContextPack autorizado.
5. Analisar com evaluator/agent selecionado.
6. Exibir findings separados de review humana.
7. Se head SHA mudar, invalidar análise anterior.
8. Gerar tasks a partir dos findings após confirmação.
9. Aprovar/merge somente sob policy.

## Limites

API rate limits, permissões do app, branch protection e disponibilidade de GitHub são refletidos na UI. Uma conexão GitHub não substitui o Git local nem autoriza operações fora de escopo.
