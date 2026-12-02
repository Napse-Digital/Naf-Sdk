# UI-10-REPOSITORIES — Repositories / Git Workspace

**Rota:** `/repositories` e `/repositories/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Conectar e inspecionar repositórios locais e suas fontes GitHub.

## 2. Layout e hierarquia visual

Repo selector; local path; remote; default/current branch; working-tree state; staged/unstaged/untracked; commits; remotes; sync health; repo role.

## 3. Dados e origem

RepositoryRef, LocalWorkspace, GitStatus, Remote, Branch, Commit, IntegrationHealth.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Conectar/remover workspace; inicializar `.napse`; refresh; fetch/pull/push (conforme policy); abrir arquivos; visualizar log; abrir worktrees.

## 5. Regras de negócio específicas

Cada repositorório tem path canônico permitido. Git source state é real. Operações destrutivas exigem preview/confirm. Organização e code repo podem ser diferentes.

## 6. Estados da tela

Git não instalado: orientar. Repo inválido: erro claro. Remote inacessível: status local continua visível. Dirty conflict: bloquear sync arriscado.

## 7. Eventos e telemetria

repository.connected/status_changed; git.fetch/push/pull; sync.failed.

## 8. Permissões e segurança

Scope de filesystem restrito a repos conectados e paths autorizados.

## 9. Critérios de aceite

AC-REPO-01: path/branch/status reais. AC-REPO-02: comando Git inválido não modifica arquivos.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
