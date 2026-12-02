# UI-17-APPROVALS — Approvals

**Rota:** `/approvals` e `/approvals/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Oferecer fila clara para decisões humanas que desbloqueiam ações e resultados.

## 2. Layout e hierarquia visual

Inbox grouped by risk/age; request detail; exact action/diff; resource/scope; evidence; consequences; policy result; approve/reject/request changes/delegate.

## 3. Dados e origem

ApprovalRequest, ApprovalDecision, PolicyDecision, Principal, Grant, Diff, Evidence.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Aprovar; rejeitar; solicitar mudança; conceder grant delimitado; revogar autorização quando permitido.

## 5. Regras de negócio específicas

Aprovação vincula exatamente action/resource/version/diff/limits. Não pode ser reutilizada em escopo diverso. Human acceptance required só passa a approved após principal autorizado.

## 6. Estados da tela

Expired request: não aceitar. Request stale porque diff mudou: invalidar e pedir nova decisão.

## 7. Eventos e telemetria

approval.requested/approved/rejected/expired/revoked.

## 8. Permissões e segurança

Somente principal autorizado sobre aquele recurso/ação pode decidir.

## 9. Critérios de aceite

AC-APP-01: aprovação stale não executa. AC-APP-02: aprovação guarda principal e versão.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
