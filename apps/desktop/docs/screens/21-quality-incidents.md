# UI-21-QUALITY-INCIDENTS — Quality, Evaluation & Incidents

**Rota:** `/quality`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Observar qualidade de agente, confiabilidade de workflow, incidentes e recovery.

## 2. Layout e hierarquia visual

Incident queue; severity; health; agent scorecards; eval runs/datasets; traces/logs; retries; dead-letter; recovery timeline.

## 3. Dados e origem

Incident, Error, Alert, Trace, EvalManifest, EvalRun, Scorecard, WorkflowRun, AgentRun.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Open/triage/assign/resolve; run eval; compare baseline; retry/recover; mute alert with rationale.

## 5. Regras de negócio específicas

Evaluator independente. Thresholds só após baseline. Run failure não vira success. Retry é limitado e idempotent ou protegido.

## 6. Estados da tela

Telemetry missing: mark unknown. Collector down: dont show healthy by default. Incident closed requires resolution/evidence.

## 7. Eventos e telemetria

incident.*; eval.started/completed; alert.*; run.recovered.

## 8. Permissões e segurança

Logs redact secrets and filter customer permissions.

## 9. Critérios de aceite

AC-QUAL-01: failed eval cannot activate agent. AC-QUAL-02: incident history and evidence persist.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
