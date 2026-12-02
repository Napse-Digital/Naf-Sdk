# UI-06-OPERATIONS — Operations / Missions / Workflows

**Rota:** `/operations` e `/missions/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Representar e controlar o pipeline operacional da Napse, de demanda a resultado.

## 2. Layout e hierarquia visual

Fila de demands; mission board; workflow list; run timeline; dependency graph; checkpoint; output/result panel; retry/cancel/pause/resume controls.

## 3. Dados e origem

Demand, Discovery, Requirement, EconomicAnalysis, SolutionArchitecture, Project, Mission, WorkflowDefinition, WorkflowRun, Step, ResultRecord.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Triar demanda; iniciar discovery; criar plano; aprovar missão; executar; pausar/retomar/cancelar; replanejar; inspecionar dependências e entregáveis.

## 5. Regras de negócio específicas

Mission tem owner/coordinator, scope, inputs, tasks, gates, budget, result contract e approval policy. WorkflowRun mantém snapshot da definição usada. Retry limitado e idempotência.

## 6. Estados da tela

Bloqueio mostra razão e responsável. Timeout mostra last checkpoint e opções seguras. Workflow indisponível não fica marcado como sucesso.

## 7. Eventos e telemetria

demand.*; mission.*; workflow_run.*; result.*; checkpoint.*.

## 8. Permissões e segurança

Aprovação prévia quando workflow/action policy exigir.

## 9. Critérios de aceite

AC-OPS-01: missão retomável. AC-OPS-02: run preserva versão do workflow. AC-OPS-03: falha mantém evidências e próximo passo.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
