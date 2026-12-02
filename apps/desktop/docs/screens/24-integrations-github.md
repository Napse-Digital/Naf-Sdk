# UI-24-INTEGRATIONS-GITHUB — Integrations / GitHub Connection

**Rota:** `/integrations/github`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Conectar contas e sistemas externos, começando pelo GitHub.

## 2. Layout e hierarquia visual

Account connection state; GitHub App Device Flow (user code, verification URI, polling/interval); Authorization Code + PKCE loopback como alternativa; scopes/permissions; repository selection; sync cursor; rate limit; last sync; errors; revoke.

## 3. Dados e origem

Integration, Account, OAuthCredentialRef, RepositoryRef, SyncCursor, IntegrationHealth.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Connect/auth; select repos; refresh; inspect scopes/rate limits; disconnect/revoke.

## 5. Regras de negócio específicas

Prefer GitHub App with fine-grained permissions and Device Flow for this desktop app. Poll only at the interval returned by GitHub; handle pending, slow_down, expired and denied states. Use offline_access/refresh tokens when enabled. Keep access/refresh tokens in the OS vault and never distribute the GitHub App private key. Ask only minimum permissions.

## 6. Estados da tela

Rate limited: backoff using server headers. Token revoked: mark disconnected.

## 7. Eventos e telemetria

integration.connected/disconnected; sync.started/completed/failed; token.revoked.

## 8. Permissões e segurança

Only controller can connect/revoke organizational account.

## 9. Critérios de aceite

AC-INT-01: token absent from repo/log. AC-INT-02: repo picker only shows accessible repos.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
