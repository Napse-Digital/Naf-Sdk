# Decisão 0002 — /settings é read-only sobre um ControlPlaneConfig agregado

Data: 2026-06-07 · Status: aceita · Origem: sessão `grill-with-docs` (F0-frontend-settings)

## Contexto

A página `/settings` (Configurações) deve cobrir 7 áreas (`docs/architecture/
naf-frontend-control-plane.md` §10): Workspace/tenant, Auth/RBAC, Model providers/
OpenRouter, Datastores, Langfuse, MCP inbound/outbound, políticas de checkpoint/retenção.

Estado do domínio hoje:

- **Não existe contrato de configuração** em `packages/core/src/naf_sdk/contracts/
  models.py` nem no catálogo de control plane.
- Há read models reais reutilizáveis: `GET /v1/memory/backends` (datastores),
  `GET /v1/connectors` (conectores) e `GET /v1/status` (fase/branding).
- ⚠️ `GET /v1/status` retorna `internal_name: "NAF SDK"` — **nunca** renderizável na UI.
- "Ambiente" (local/staging/prod) ainda **não é** campo de backend; é constante de frontend.
- F0 adia auth real, persistência e binding real de provider.

## Decisão

1. `/settings` é um **painel read-only** em F0: observa configuração; não persiste.
   Edição aparece como afordância "em breve". (DESIGN §2 — control plane observa.)
2. Glossário (`apps/web/CONTEXT.md`): **Workspace** = rótulo Napse-facing de _tenant_;
   **Ambiente** é eixo separado e read-only. "tenant" não aparece na UI.
3. As áreas sem contrato serão expostas por **um único read model agregado**,
   `ControlPlaneConfig`, via `GET /v1/config` (workspace, environment, model defaults,
   observability, retention, MCP surfaces) — missão Codex `F0-control-plane-config-readmodel`.
4. Até existir, o frontend usa **projeções tipadas** em `lib/mocks/settings.ts`,
   marcadas explicitamente como `pending`, sem virar fonte de verdade nem criar shape
   paralelo em `contracts.ts` (esse espelho é reservado a contratos reais).
5. Estados (DESIGN §9) **honestos**: `ready` read-only onde há valor/decisão real;
   projeção `pending` para identidade do Workspace; "planejado/em breve" para Auth/RBAC;
   **nunca** `BlockedState` para algo que apenas não foi construído.

## Consequências

- Frontend avança sem inflar a superfície da API; quando `GET /v1/config` existir,
  `/settings` troca o mock por client sem mudar a IA da página.
- O agregado é um ponto único de evolução; granularidade vem depois, se houver
  necessidade real (ver alternativa).
- A página deve filtrar `internal_name` de `/v1/status` para não quebrar o gate
  `rg "NAF SDK" apps/web/src`.

## Alternativas consideradas

- **Endpoints granulares** (`/v1/config/workspace`, `/config/models`, …): rejeitado em
  F0 por aumentar superfície prematuramente e fugir da cadência "um read model por página".
  Pode ser reaberto se uma área precisar de ciclo de vida próprio.
- **Sem contrato (projection-only permanente)**: rejeitado por deixar `/settings` sem
  caminho contract-first para dados reais.

## Relacionada

- [[0001-workflows-canvas-pattern-driven]] — mesma postura contract-first: frontend
  não inventa shape que o backend não consome; contrato novo é missão do Codex.
