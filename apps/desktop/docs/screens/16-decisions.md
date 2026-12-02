# UI-16-DECISIONS — Decisions

**Rota:** `/decisions`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Registrar e consultar escolhas autorizadas da organização e seus fundamentos.

## 2. Layout e hierarquia visual

Decision list; detail com contexto, alternativas, rationale, evidence, author, date, scope, status, supersedes/superseded by, affected entities.

## 3. Dados e origem

Decision, Alternative, Evidence, Principal, Policy, EntityRef, Event.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Propor; aprovar; rejeitar; revisar; supersede; relacionar policy/ADR/roadmap.

## 5. Regras de negócio específicas

Decisão proposta não é fato vigente. Decisão aprovada inclui ator com autoridade, scope e effective time. Alterações históricas não são apagadas.

## 6. Estados da tela

Conflito: exibir versões. Decisão sem aprovador: manter proposed.

## 7. Eventos e telemetria

decision.proposed/approved/rejected/superseded.

## 8. Permissões e segurança

Alterar princípios/policies/estrutura central exige controlador.

## 9. Critérios de aceite

AC-DEC-01: decisão aprovada é versionada. AC-DEC-02: decisão rejeitada não some do histórico.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
