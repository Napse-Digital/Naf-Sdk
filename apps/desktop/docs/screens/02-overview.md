# UI-02-OVERVIEW — Overview / Operational Dashboard

**Rota:** `/overview`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Dar uma visão resumida e verificável da situação atual da Napse.

## 2. Layout e hierarquia visual

Cabeçalho com escopo/período; KPIs de negócio e operação; projetos/demandas ativas; missões e execuções; bloqueios/incidentes; decisões e aprovações; custos/uso; atividade recente; health e freshness.

## 3. Dados e origem

MetricDefinition/Observation, Customer, Project, Demand, Mission, Task, AgentRun, Incident, Decision, Approval, CostItem, Event.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Filtrar período/domínio; drill-down; abrir incidente; revisar aprovação; navegar até projeto, missão, evento e evidência.

## 5. Regras de negócio específicas

Cada KPI mostra fórmula, fonte, unidade, instante de atualização, qualidade e owner. Sem fonte: “—”/não conectado. Nunca inventar números. Agregações stale/partial recebem status visível.

## 6. Estados da tela

Loading por seção; vazio específico por widget; stale com timestamp; erro isolado; sem repositório usar empty state de setup.

## 7. Eventos e telemetria

kpi.refreshed, projection.stale, incident.opened, approval.requested, event.recorded.

## 8. Permissões e segurança

Leitura filtrada por acesso; dados de clientes respeitam isolamento e classificação.

## 9. Critérios de aceite

AC-OV-01: cada KPI abre sua definição e registros de origem. AC-OV-02: sem dados conectados não há métricas fictícias.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
