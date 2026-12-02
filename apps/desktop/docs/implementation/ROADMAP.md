# Roadmap técnico

## I0 — Desktop + Git Todo

- Electron Main/Preload/Renderer seguro.
- Selecionar ou inicializar workspace Git.
- `.napse/` e schema de organização.
- Tarefa Markdown/YAML create/list/update-status.
- Git status e dirty state.
- Testes de provider health locais e cloud endpoints.
- Windows packaging e CI multi-platform.

## I1 — GitHub & Review

- GitHub App Device Flow (user code, polling, `offline_access`, refresh/revoke); Authorization Code + PKCE S256/loopback como alternativa.
- Secure token storage.
- Repo picker, Issues, PRs, diffs, review threads, CI checks.
- Vinculação PR↔task/mission.
- Análise assistida, findings e task generation.
- Escritas GitHub sob A1.

## I2 — Provider Router & Chat

- Provider adapters oficiais.
- Streaming, cancellation, context/usage.
- Model profile e capability registry.
- Local-first routing, egress classification e cloud fallback opt-in.
- Cost ledger.

## I3 — MCP Control Plane

- MCP v2 Client.
- stdio e Streamable HTTP.
- Server registry, discovery, tool schema, resources/prompts.
- Tool grants, approval, audit, redaction e SSRF protections.

## I4 — Agent Runtime

- Configurar e descobrir CLIs locais.
- Process supervision e PTY.
- Streaming de sessões, cancelamento, resume/handoff.
- Worktrees por task e associação de arquivos/diffs/commits.
- Run/event persistence.

## I5 — Mission, Workflow, Result e Evidence

- Planner/coordinator.
- Mission DAG e workflow versionado.
- Checkpoints, budgets, retries, idempotency.
- Evaluator independente, result contracts, evidence registry e HITL.

## I6 — Organização e conhecimento

- Registry canônico; relações; clientes/projetos/demandas.
- Source/claim registry; context pack e memória.
- Conflitos, temporalidade, trust e freshness.

## I7 — Governance

- Principals, roles, grants, policy engine, A0–A3, approvals, audit explorer.
- Provas de falha fechada e revogação.

## I8 — Quality, Finance e Assets

- Observabilidade, incidentes, scorecards, métricas e custo por resultado.
- Asset candidates, eval, promotion, versioning e reuse.

## Vertical slice prioritária pós-I0

Conectar uma execução de agente de código real a uma tarefa real: gerar missão, selecionar modelo local, iniciar processo em worktree isolada, observar output/arquivos, inspecionar diff, executar testes, apresentar evidências e exigir aprovação no gate correto. Essa fatia demonstra o valor específico da interface do duplo.
