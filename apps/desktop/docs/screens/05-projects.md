# UI-05-PROJECTS — Projects

**Rota:** `/projects` e `/projects/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Coordenar projeto, cliente, objetivos, entregáveis, risco e capacidade de entrega.

## 2. Layout e hierarquia visual

Lista com filtros; detalhe com summary, status, owner, customer, milestones, timeline, tasks, missions, repos, deliverables, KPIs, budget/cost e decisions.

## 3. Dados e origem

Project, Customer, Demand, Mission, Task, Deliverable, RepositoryRef, Metric, Risk, Decision.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Criar/editar; adicionar milestone; vincular tarefa/missão/repo; replanejar; marcar bloqueio; concluir/entregar; abrir evidência.

## 5. Regras de negócio específicas

Projeto não duplica task; relações apontam por ID. Status precisa respeitar estados permitidos. Métricas exibem fórmula e fonte.

## 6. Estados da tela

Sem projeto: criar/importar. Integração parcial: marcar campos não sincronizados. Projeto arquivado é consultável, não deletado.

## 7. Eventos e telemetria

project.created/updated/status_changed; milestone.*; relation.created.

## 8. Permissões e segurança

Cliente e contrato só aparecem a principals com permissão.

## 9. Critérios de aceite

AC-PROJ-01: projeto abre tarefas relacionadas. AC-PROJ-02: status e métricas têm origem e timestamp.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
