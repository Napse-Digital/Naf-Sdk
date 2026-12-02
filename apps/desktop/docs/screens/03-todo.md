# UI-03-TODO — Todo Board / List / Inbox

**Rota:** `/todo`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Gerenciar o trabalho da Napse com experiência compacta e próxima ao Linear, mantendo Git como registro canônico.

## 2. Layout e hierarquia visual

Views Board, List, Inbox/My Work e Backlog; grupos por status/priority/project/assignee; busca e filtros; quick-add; contadores; indicador de dirty state e origem Git.

## 3. Dados e origem

Task files em `.napse/tasks/`; campos id/title/status/priority/project/mission/assignee/labels/dependencies/dates/criteria.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Criar; editar; arquivar; reordenar; alterar status/prioridade/assignee; adicionar labels; filtrar; agrupar; delegar; converter em missão; abrir detalhe.

## 5. Regras de negócio específicas

Toda tarefa vive em Markdown/YAML versionado. Drag/drop gera transição validada e write no arquivo; não persiste apenas no cache. Dependências pendentes bloqueiam ready/in_progress. Alteração não implica commit/push.

## 6. Estados da tela

Sem repo: conectar. Repo sem `.napse`: inicializar. Sem tarefas: empty state com create. Conflito: resolver antes de gravar. Offline: leitura/escrita local continua disponível.

## 7. Eventos e telemetria

task.created, task.updated, task.status_changed, task.assigned, task.archived, dependency.changed.

## 8. Permissões e segurança

Escritas humanas/agentes respeitam grants. Agente só altera campos permitidos.

## 9. Critérios de aceite

AC-TODO-01: tarefa cria arquivo Git e reabre. AC-TODO-02: status aparece no Git diff. AC-TODO-03: conflito não sobrescreve a versão remota.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
