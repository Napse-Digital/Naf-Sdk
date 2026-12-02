# UI-25-SETTINGS — Settings / Local Security

**Rota:** `/settings`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Administrar preferências locais, caminhos, vault, atualização, diagnósticos e export.

## 2. Layout e hierarquia visual

General; workspaces; secrets vault status; provider defaults; Git CLI location; agent runtime discovery; network/security; updates; logs; diagnostics.

## 3. Dados e origem

LocalPreferences, WorkspaceRegistry, VaultStatus, RuntimeCapability, UpdateChannel.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Select workspace; initialize repo; rotate/remove secret; configure runtime path; export diagnostics redacted; check updates.

## 5. Regras de negócio específicas

Preferences are machine-local and non-canonical unless explicitly versioned. Secrets never export. Diagnostics redact tokens/PII. Security fallback plaintext prohibited.

## 6. Estados da tela

Vault unavailable: show setup path and block secret writes. Update offline: remain on current version.

## 7. Eventos e telemetria

settings.changed; vault.status_changed; update.checked.

## 8. Permissões e segurança

Local machine owner only unless controlled profile.

## 9. Critérios de aceite

AC-SET-01: no secrets exported. AC-SET-02: runtime diagnostic redact. AC-SET-03: app runs offline.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
