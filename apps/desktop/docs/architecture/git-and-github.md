# Git e GitHub

## Autoridade por domínio

- Git é a fonte canônica de código, testes, documentação, ADRs, políticas e artefatos versionáveis.
- GitHub Issues são os work items canônicos; GitHub Project #1 é o quadro operacional único que reúne os repositórios Napse-Digital.
- O Project organiza prioridades, status, owners e relações. A Issue preserva objetivo, contexto, critérios de aceite, risco, estratégia de entrega e evidências.
- O Desktop conecta vários repositórios ao mesmo Project #1. Não criar um segundo board nem um repositório central para tarefas.
- `.napse/tasks/` e o Todo Markdown já existente são legado de leitura durante a migração; não criar novas tarefas ali.
- SQLite/cache local mantém projeções e estado operacional (runs, locks, eventos, checkpoints e outbox), sem substituir Issue, Project ou Git.

## Intake e multi-repositório

Cada pedido passa por intake preview antes de criar Issues. O preview classifica os repositórios, divide o trabalho em Issues por repositório, liga dependências por mission ID, define critérios de aceite, risco, qualidade, perfil de branch/PR e aprovações. A gravação de Issues e itens do Project ocorre após confirmação/grant.

## Estratégia de branch e PR

Não existe política universal de trunk-only ou de PR obrigatório. Cada projeto escolhe um perfil:
- `rapid`: branches curtas; PR opcional para mudanças pequenas e low-risk quando permitido; push direto/auto-merge depende de grant, QGs verdes e regras GitHub.
- `standard`: branch curta por Issue; PR para mudanças de código que requerem revisão.
- `strict`: branch + PR obrigatórios, revisão humana e suites adicionais.

O intake define `none`, `draft`, `required` ou `multi_repo` para cada tarefa. O diff real é reavaliado antes de publicar PR. A tarefa pode elevar rigor do perfil, não reduzir controles de segurança/produção.

## Branches e commits

Padrões sugeridos: `feat/<issue>-<slug>`, `fix/<issue>-<slug>`, `refactor/<issue>-<slug>`, `hotfix/<issue>-<slug>`, `docs/<issue>-<slug>`.

Todos os commits usam Conventional Commits: `<type>(<scope>)!: <summary>`. Tipos: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. Um commit por unidade lógica coerente. Títulos de PR usam a mesma convenção. PR body referencia Issue(s), risco, testes, evidências, impacto, rollback e approvals.

## Concorrência

- Um run escritor por Issue/worktree, com lock/lease.
- Várias worktrees podem operar em paralelo, inclusive no mesmo repo, desde que não editem simultaneamente o mesmo working tree nem paths compartilhados.
- Dependências multi-repo são explícitas; merge não acontece apenas porque o agente terminou.
- Rebase/merge conflict com risco semântico requer intervenção; não resolver silenciosamente por LLM.

## Quality gates

- QG0 intake antes de criar Issue.
- QG1 pre-commit: diff staged, formatação/lint rápido, schema e secret scan.
- QG1b commit-msg: Conventional Commits.
- QG2 CI: testes, tipos, build, contratos e checks de segurança aplicáveis.
- QG3 review: análise independente, evidências e SHA fixado.
- QG4 merge: checks atuais, aprovação/grant e regras do repo.
- QG5 pós-merge/deploy: smoke/health e rollback.

Hook local não substitui CI; CI repete os gates críticos. Os quality profiles são configurados por repositório.

## Review workflow

1. Buscar Issue, PR e registrar base/head SHA.
2. Baixar patch, checks e comentários relevantes.
3. Associar Issue, missão, perfil, critérios e risk assessment.
4. Preparar ContextPack autorizado.
5. Executar análise independente e mostrar findings separados da aprovação humana.
6. Se head SHA mudar, invalidar análise/checks derivados do SHA antigo.
7. Corrigir/reexecutar somente dentro dos grants.
8. Aprovar/mergear sob policy e branch rules.

## Limites

API rate limits, permissões do App, branch protection e indisponibilidade são refletidos na UI. Nenhum grant genérico autoriza operações fora do escopo. O fluxo deve aceitar diferenças de proteção/configuração entre repositórios.
