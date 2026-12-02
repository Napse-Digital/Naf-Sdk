# UI-12-REVIEW-CENTER — Review Center / Pull Request Detail

**Rota:** `/review` e `/review/:repo/:number`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Revisar PR e trabalho de agentes antes de aceitar mudanças.

## 2. Layout e hierarquia visual

PR inbox; filters; status checks; summary; commit list; files changed; split/unified diff; inline comments; review threads; findings; criteria; risk/evidence; merge controls.

## 3. Dados e origem

PullRequest, Review, ReviewThread, Diff, CheckRun, Commit, Task, Mission, Finding, Evidence.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Analisar com agente; adicionar comentário; request changes; aprovar review; gerar tarefa; re-run checks; merge quando autorizado.

## 5. Regras de negócio específicas

AI finding separado de human review. Análise referencia head SHA; se SHA mudar, invalidar findings antigos. CI verde não equivale a aceite funcional. Merge A1 default.

## 6. Estados da tela

PR desconectada: mostrar cache com timestamp e estado stale. Diff grande: paginação/limite. Merge conflict: bloquear merge e orientar.

## 7. Eventos e telemetria

pull_request.*; review.*; check_run.*; finding.created; merge.requested/merged.

## 8. Permissões e segurança

Aprovação/merge exige permission e policy compatíveis; autor não se autoaprova se policy impedir.

## 9. Critérios de aceite

AC-PR-01: análise é associada a head SHA. AC-PR-02: merge sem grant é bloqueado. AC-PR-03: findings derivam tasks com confirmação.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
