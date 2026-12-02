# UI-04-TASK-DETAIL — Task Detail / Creation / Edit

**Rota:** `/tasks/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Apresentar contexto, execução, critérios e resultado de uma tarefa em um lugar navegável.

## 2. Layout e hierarquia visual

Detalhe/painel lateral com título, status, priority, owner; descrição; contexto; critérios; dependências; project/mission/repo links; comments/activity; agent runs; diffs/evidence; metadata e history.

## 3. Dados e origem

TaskRecord, Mission, Project, Dependency, AgentRun, Evidence, Approval, Event.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Editar campos; alterar estado; adicionar critério; atribuir; associar projeto/missão; executar/delegar; solicitar aprovação; cancelar/arquivar.

## 5. Regras de negócio específicas

ID imutável. Antes de executar, exigir objetivo, contexto, escopo e critérios. Critérios concluídos não se autoaprovam se HITL requerido. Cada write registra evento e altera o arquivo canônico.

## 6. Estados da tela

Task inexistente: 404 com link ao repo. Parse inválido: erro de schema sem corrigir arquivo automaticamente. Dirty/conflict: mostrar status e diff.

## 7. Eventos e telemetria

task.*; mission.created; agent_run.started; result.produced; approval.requested.

## 8. Permissões e segurança

Mostrar ações disponíveis de acordo com grant, mas revalidar no Main/Core.

## 9. Critérios de aceite

AC-TASK-01: detalhe aponta sourcePath. AC-TASK-02: edição mantém histórico Git. AC-TASK-03: done exige critérios e aprovação quando configurada.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
