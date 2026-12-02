# UI-20-GOVERNANCE — Governance & Autonomy

**Rota:** `/governance`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Administrar identidade, permission, policy, grants, autonomia, risco e auditoria.

## 2. Layout e hierarquia visual

Principal registry; roles; permission matrix; grants; A0-A3 map; policy editor/version history; audit explorer; revoke controls.

## 3. Dados e origem

Principal, Role, Permission, Grant, Policy, PolicyDecision, AuditEvent, Risk.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Grant/revoke; define scope/limits/expiry; version policy; inspect denied action; lower/raise autonomy.

## 5. Regras de negócio específicas

A4 prohibited. Raising autonomy requires evidence, eval and approval. Lower/revoke can be immediate. Policy changes versioned and auditable. Agent role names confer no rights.

## 6. Estados da tela

Policy engine unavailable: block sensitive write. Expired grants highlighted and not effective.

## 7. Eventos e telemetria

grant.created/revoked/expired; policy.versioned; policy.denied; autonomy.changed.

## 8. Permissões e segurança

Only controller/admin authorized by policy can change governance.

## 9. Critérios de aceite

AC-GOV-01: ungranted write denied. AC-GOV-02: revoke blocks future calls. AC-GOV-03: policy version persisted.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
