# UI-22-FINANCE — Finance & Cost Analysis

**Rota:** `/finance`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Expor economia organizacional e custos de produção de inteligência com fonte confiável.

## 2. Layout e hierarquia visual

Revenue/cash/cost/margin cards; project/customer breakdown; provider spend; cost by mission/result; forecast; source freshness.

## 3. Dados e origem

RevenueItem, CostItem, Invoice, Payment, Budget, MarginSnapshot, UsageRecord, ResultRecord.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Filter period; inspect source; set budget/threshold; export; reconcile discrepancy.

## 5. Regras de negócio específicas

Sem fonte financeira: não estimar/mostrar números como realizados. Modelo cost per result inclui modelos, tools, infra, human time and rework when available.

## 6. Estados da tela

Integration offline: show last sync + stale tag. Missing denominator: KPI not computed.

## 7. Eventos e telemetria

finance.sync; budget.threshold_reached; cost.attributed.

## 8. Permissões e segurança

Finance values restricted. External payments require separate policy.

## 9. Critérios de aceite

AC-FIN-01: every amount shows currency/source/time. AC-FIN-02: no fake revenue/margin.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
