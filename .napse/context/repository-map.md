# NAF SDK — Repository Map

> Mapa canônico local gerado a partir de arquivos rastreados e novos arquivos planejados para commit. Deve ser atualizado sempre que arquivos forem adicionados, removidos ou tiverem função alterada.

Última atualização: 2026-06-07

## Adições 2026-06-07 — Coding Coordinator / AI-first layer

| Caminho | Camada | Função | Status | Relação |
|---|---|---|---|---|
| `.napse/context/context-packs/.gitkeep` | harness/cache | Diretório versionado para context packs governados por missão. | configuração/asset | checkpoint/harness |
| `.napse/context/context-packs/mission-001-coding-agent.json` | harness/cache | Context pack smoke gerado pelo Coding Coordinator. | gerado | checkpoint/harness |
| `.napse/context/repo-graph.json` | harness/cache | Grafo Graphify local do repositório. | gerado | checkpoint/harness |
| `.napse/context/repo-understanding.json` | harness/cache | Sumário estrutural do repositório usado pelo agente. | gerado | checkpoint/harness |
| `.napse/evals/coding-agent-smoke.yaml` | harness/cache | Manifesto de eval smoke do Coding Coordinator. | implementado | gates |
| `.napse/evals/prompt-injection.yaml` | harness/cache | Eval de quarentena/confiança para memória recuperada. | implementado | gates |
| `.napse/evals/retrieval-smoke.yaml` | harness/cache | Eval de recuperação de memória/context pack. | implementado | gates |
| `.napse/evals/scope-boundary.yaml` | harness/cache | Eval de roteamento Codex/Claude por escopo. | implementado | gates |
| `.napse/memory/episodes/.gitkeep` | harness/cache | Diretório versionado para memória episódica sumarizada. | configuração/asset | checkpoint/harness |
| `.napse/memory/episodes/mission-001-coding-agent.json` | harness/cache | Episódio smoke documentado pelo agente ao fim da missão. | gerado | checkpoint/harness |
| `.napse/memory/manifests/.gitkeep` | harness/cache | Diretório versionado para manifestos de memória. | configuração/asset | checkpoint/harness |
| `.napse/memory/quarantine/.gitkeep` | harness/cache | Diretório versionado para itens rejeitados/quarentenados. | configuração/asset | checkpoint/harness |
| `.napse/missions/handoffs/.gitkeep` | harness/cache | Diretório versionado para handoffs Codex/Claude. | configuração/asset | checkpoint/harness |
| `.napse/missions/mission-001-coding-agent.yaml` | harness/cache | Missão local smoke do Coding Coordinator. | implementado | checkpoint/harness |
| `.napse/policies/freshness.yaml` | harness/cache | Política de frescor/revalidação de memória. | implementado | checkpoint/harness |
| `.napse/policies/retrieval.yaml` | harness/cache | Política de retrieval/context pack. | implementado | checkpoint/harness |
| `.napse/policies/scope.yaml` | harness/cache | Política de escopo e ownership Codex/Claude. | implementado | checkpoint/harness |
| `.napse/policies/trust-levels.yaml` | harness/cache | Política de confiança das fontes de memória. | implementado | checkpoint/harness |
| `apps/worker/src/naf_worker/graphs/__init__.py` | app:worker | Namespace dos grafos executáveis pelo worker. | implementado | worker |
| `apps/worker/src/naf_worker/graphs/coding_agent/__init__.py` | app:worker | Export do Coding Coordinator no worker. | implementado | worker |
| `apps/worker/src/naf_worker/graphs/coding_agent/graph.py` | app:worker | Wrapper fino do grafo LangGraph do core. | implementado | worker |
| `docs/adr/ADR-0006-langgraph-coding-agent.md` | docs | ADR do Coding Coordinator em LangGraph. | documentação | arquitetura |
| `docs/adr/ADR-0007-semantic-memory-four-stores.md` | docs | ADR da memória semântica em quatro stores. | documentação | arquitetura |
| `docs/adr/ADR-0008-agent-ownership-and-nomenclature.md` | docs | ADR de ownership Codex/Claude e nomenclatura. | documentação | arquitetura |
| `docs/architecture/coding-agent-langgraph.md` | docs | Desenho técnico do grafo do Coding Coordinator. | documentação | arquitetura |
| `docs/architecture/semantic-memory.md` | docs | Desenho técnico de Postgres, Redis/cache, Qdrant e Neo4j/Graphify. | documentação | arquitetura |
| `docs/runbooks/run-coding-agent-local.md` | docs | Runbook local para graphify, memória, missão e gates. | documentação | operação |
| `infra/migrations/versions/0002_memory_items.py` | infra | Migração Postgres para `naf_memory_items`, source of truth da memória. | implementado | memória |
| `packages/connectors/src/naf_connectors/qdrant/__init__.py` | package:connectors | Export do adapter Qdrant HTTP. | implementado | memória |
| `packages/connectors/src/naf_connectors/qdrant/memory_store.py` | package:connectors | Store vetorial Qdrant via HTTP stdlib. | implementado | memória |
| `packages/core/src/naf_sdk/coding_agent/__init__.py` | package:core | Export de roteamento Codex/Claude. | implementado | core/runtime |
| `packages/core/src/naf_sdk/coding_agent/routing.py` | package:core | Classificador de escopo e destino do agente. | implementado | core/runtime |
| `packages/core/src/naf_sdk/graphify/__init__.py` | package:core | Export de Graphify. | implementado | core/runtime |
| `packages/core/src/naf_sdk/graphify/repository.py` | package:core | Graphify local de módulos, arquivos, testes e docs. | implementado | core/runtime |
| `packages/core/src/naf_sdk/memory/chunker.py` | package:core | Chunkers para doc, código, decisão e episódio. | implementado | memória |
| `packages/core/src/naf_sdk/memory/context_pack.py` | package:core | Builder de context pack governado. | implementado | memória |
| `packages/core/src/naf_sdk/memory/policies.py` | package:core | Políticas de prompt injection e frescor. | implementado | memória |
| `packages/core/src/naf_sdk/memory/store.py` | package:core | Store in-memory/Postgres e validação de cache ativo. | implementado | memória |
| `packages/core/src/naf_sdk/runtime/coding_agent/__init__.py` | package:core | Export do grafo LangGraph do Coding Coordinator. | implementado | core/runtime |
| `packages/core/src/naf_sdk/runtime/coding_agent/graph.py` | package:core | Grafo LangGraph local-first do Coding Coordinator. | implementado | core/runtime |
| `tests/unit/test_cli_coding_agent.py` | tests | Testes CLI de understand/graphify/memory/mission/eval. | implementado | gates |
| `tests/unit/test_coding_agent_graph.py` | tests | Teste smoke do grafo LangGraph. | implementado | gates |
| `tests/unit/test_coding_agent_scope.py` | tests | Testes de roteamento Codex/Claude. | implementado | gates |
| `tests/unit/test_context_pack.py` | tests | Teste do builder de context pack. | implementado | gates |
| `tests/unit/test_graphify.py` | tests | Testes do Graphify local. | implementado | gates |
| `tests/unit/test_memory_chunker.py` | tests | Testes dos chunkers de memória. | implementado | gates |
| `tests/unit/test_memory_policies.py` | tests | Testes de políticas de memória. | implementado | gates |
| `tests/unit/test_memory_store.py` | tests | Testes de store, busca e limpeza de missões concluídas. | implementado | gates |
| `tests/unit/test_qdrant_memory_store.py` | tests | Testes do adapter Qdrant com transport fake. | implementado | gates |

| Caminho | Camada | Função | Status | Relação |
|---|---|---|---|---|
| `.env.example` | repo-config | Documento ou arquivo de suporte do repositório. | configuração/asset | base |
| `.github/workflows/ci.yml` | ci | CI/CD e gates automatizados. | configuração/asset | CI/CD |
| `.gitignore` | repo-config | Documento ou arquivo de suporte do repositório. | documentação | base |
| `.mcp.json` | repo-config | Documento ou arquivo de suporte do repositório. | configuração/asset | base |
| `.napse/config.yaml` | harness/cache | Documento ou arquivo de suporte do repositório. | configuração/asset | checkpoint/harness |
| `.napse/context/architecture.md` | harness/cache | Cache operacional de contexto, fontes e mapa. | documentação | checkpoint/harness |
| `.napse/context/product.md` | harness/cache | Cache operacional de contexto, fontes e mapa. | documentação | checkpoint/harness |
| `.napse/context/repository-map.md` | harness/cache | Cache operacional de contexto, fontes e mapa. | documentação | checkpoint/harness |
| `.napse/context/sources.yaml` | harness/cache | Cache operacional de contexto, fontes e mapa. | configuração/asset | checkpoint/harness |
| `.napse/decisions/README.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/evals/agents/knowledge-management.yaml` | harness/cache | Contratos e baselines de eval por agente. | pendente/bloqueado | checkpoint/harness |
| `.napse/evals/agents/README.md` | harness/cache | Contratos e baselines de eval por agente. | documentação | checkpoint/harness |
| `.napse/evals/README.md` | harness/cache | Contratos e baselines de eval por agente. | documentação | checkpoint/harness |
| `.napse/init.ps1` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/init.sh` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/memory/LEARNINGS.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/missions/F0-agent-completion-rules.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/F0-backend-cli-mcp-ci-memory.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/F0-control-plane-chat-contracts.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/F0-control-plane-contracts-agenda.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/F0-control-plane-events-audit.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/F0-control-plane-workflows-readmodel.md` | harness/cache | Missão local Codex para read model canônico de workflows. | documentação | checkpoint/harness |
| `.napse/missions/F0-frontend-control-plane.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/M0.11-linear-reconcile.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/M0.12-state-sync.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/M0.13-harness-chavess-evals.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/M0.14-dynamic-workflows.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/missions/M0-bootstrap.md` | harness/cache | Missões locais assinadas por agente. | documentação | checkpoint/harness |
| `.napse/progress.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/tasks/NAPSE-30.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/tasks/NAPSE-35.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `.napse/tasks/README.md` | harness/cache | Documento ou arquivo de suporte do repositório. | documentação | checkpoint/harness |
| `AGENTS.md` | agent-contract | Documento ou arquivo de suporte do repositório. | documentação | base |
| `agents/knowledge-management/README.md` | agents | Documento ou arquivo de suporte do repositório. | documentação | base |
| `apps/api/pyproject.toml` | app:api | Configura workspace, pacote ou dependências Python. | configuração/asset | contrato REST |
| `apps/api/README.md` | app:api | Servidor backend/API e configuração FastAPI. | documentação | contrato REST |
| `apps/api/src/naf_api/__init__.py` | app:api | Servidor backend/API e configuração FastAPI. | implementado | contrato REST |
| `apps/api/src/naf_api/app.py` | app:api | Servidor backend/API e configuração FastAPI. | implementado | contrato REST |
| `apps/api/src/naf_api/config.py` | app:api | Servidor backend/API e configuração FastAPI. | implementado | contrato REST |
| `apps/api/src/naf_api/routes/__init__.py` | app:api | Adapter REST fino sobre contratos e serviços do core. | implementado | contrato REST |
| `apps/api/src/naf_api/routes/contracts.py` | app:api | Adapter REST fino sobre contratos e serviços do core. | implementado | contrato REST |
| `apps/api/src/naf_api/routes/health.py` | app:api | Adapter REST fino sobre contratos e serviços do core. | implementado | contrato REST |
| `apps/mcp/pyproject.toml` | app:mcp | Configura workspace, pacote ou dependências Python. | configuração/asset | contrato MCP |
| `apps/mcp/README.md` | app:mcp | Servidor/descritores MCP derivados dos contratos REST/core. | documentação | contrato MCP |
| `apps/mcp/src/naf_mcp/__init__.py` | app:mcp | Servidor/descritores MCP derivados dos contratos REST/core. | implementado | contrato MCP |
| `apps/mcp/src/naf_mcp/server.py` | app:mcp | Servidor/descritores MCP derivados dos contratos REST/core. | implementado | contrato MCP |
| `apps/mcp/src/naf_mcp/tools.py` | app:mcp | Servidor/descritores MCP derivados dos contratos REST/core. | implementado | contrato MCP |
| `apps/web/.env.example` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/.gitignore` | app:web | Documento ou arquivo de suporte do repositório. | documentação | frontend/control-plane |
| `apps/web/AGENTS.md` | app:web | Documento ou arquivo de suporte do repositório. | documentação | frontend/control-plane |
| `apps/web/CLAUDE.md` | app:web | Documento ou arquivo de suporte do repositório. | documentação | frontend/control-plane |
| `apps/web/components.json` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/DESIGN.md` | app:web | Documento ou arquivo de suporte do repositório. | documentação | frontend/control-plane |
| `apps/web/eslint.config.mjs` | app:web | Documento ou arquivo de suporte do repositório. | implementado | frontend/control-plane |
| `apps/web/next.config.ts` | app:web | Documento ou arquivo de suporte do repositório. | implementado | frontend/control-plane |
| `apps/web/package.json` | app:web | Configura pacote ou dependências do app web. | configuração/asset | frontend/control-plane |
| `apps/web/pnpm-lock.yaml` | app:web | Configura pacote ou dependências do app web. | configuração/asset | frontend/control-plane |
| `apps/web/pnpm-workspace.yaml` | app:web | Configura pacote ou dependências do app web. | configuração/asset | frontend/control-plane |
| `apps/web/postcss.config.mjs` | app:web | Documento ou arquivo de suporte do repositório. | implementado | frontend/control-plane |
| `apps/web/public/brand/agent.png` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/brand/agent-2.png` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/brand/agent-3.png` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/brand/bg.png` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/brand/logo-lockup.png` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/file.svg` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/globe.svg` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/next.svg` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/vercel.svg` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/public/window.svg` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/web/README.md` | app:web | Documento ou arquivo de suporte do repositório. | documentação | frontend/control-plane |
| `apps/web/src/app/(app)/agenda/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/(app)/agents/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/(app)/chat/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/(app)/dashboard/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/(app)/integrations/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/(app)/layout.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/favicon.ico` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | configuração/asset | frontend/control-plane |
| `apps/web/src/app/globals.css` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/layout.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/login/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/app/page.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/agenda/agenda-calendar.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/agents/agent-detail.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/agents/agents-view.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/agents/eval-badge.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/app-shell/sidebar.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/app-shell/soon-button.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/app-shell/topbar.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/auth/login-form.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/brand/logo.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/chat/chat-view.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/chat/context-panel.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/chat/message-bubble.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/dashboard/orchestration-canvas.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/integrations/connector-detail.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/integrations/ecosystem-graph.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/integrations/integrations-view.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/marketing/reveal.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/marketing/site-footer.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/marketing/site-header.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/avatar.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/badge.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/button.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/card.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/dialog.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/dropdown-menu.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/input.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/label.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/scroll-area.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/select.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/separator.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/sheet.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/skeleton.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/sonner.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/switch.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/table.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/tabs.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/textarea.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/components/ui/tooltip.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/agenda.ts` | app:web | Mock tipado de eventos da Agenda (AgendaEvent canônico). | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/agents.ts` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/chat.ts` | app:web | Mock tipado do Chat (projeção de frontend; pendente de contrato Message/ChatThread do Codex). | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/contracts.ts` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/dashboard.ts` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/lib/mocks/integrations.ts` | app:web | Mock tipado de Integrações (espelha o read model list_tool_connectors). | implementado | frontend/control-plane |
| `apps/web/src/lib/nav.tsx` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/src/lib/utils.ts` | app:web | Interface visual Napse/control plane, sem lógica central do framework. | implementado | frontend/control-plane |
| `apps/web/tsconfig.json` | app:web | Documento ou arquivo de suporte do repositório. | configuração/asset | frontend/control-plane |
| `apps/worker/pyproject.toml` | app:worker | Configura workspace, pacote ou dependências Python. | configuração/asset | base |
| `apps/worker/README.md` | app:worker | Documento ou arquivo de suporte do repositório. | documentação | base |
| `apps/worker/src/naf_worker/__init__.py` | app:worker | Documento ou arquivo de suporte do repositório. | implementado | base |
| `CLAUDE.md` | agent-contract | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/adr/README.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/architecture/control-planes-report.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/architecture/harness-chavess-audit.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/architecture/naf-cli-control-plane.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/architecture/naf-frontend-control-plane.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/architecture/README.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `docs/prompts/NAF_SDK_MASTER_PROMPT.md` | docs | Prompt canônico e regras operacionais dos agentes. | documentação | base |
| `docs/runbooks/README.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `infra/ci/README.md` | infra | Documento ou arquivo de suporte do repositório. | documentação | base |
| `infra/compose/.env.example` | infra | Infraestrutura, imagem, compose ou migração. | configuração/asset | base |
| `infra/compose/docker-compose.override.yml` | infra | Infraestrutura, imagem, compose ou migração. | configuração/asset | base |
| `infra/compose/docker-compose.yml` | infra | Infraestrutura, imagem, compose ou migração. | configuração/asset | base |
| `infra/compose/init-db/01-create-langfuse-db.sql` | infra | Infraestrutura, imagem, compose ou migração. | configuração/asset | base |
| `infra/compose/README.md` | infra | Infraestrutura, imagem, compose ou migração. | documentação | base |
| `infra/docker/Dockerfile.naf-api` | infra | Infraestrutura, imagem, compose ou migração. | documentação | base |
| `infra/docker/Dockerfile.naf-worker` | infra | Infraestrutura, imagem, compose ou migração. | documentação | base |
| `infra/docker/README.md` | infra | Documento ou arquivo de suporte do repositório. | documentação | base |
| `infra/migrations/alembic.ini` | infra | Infraestrutura, imagem, compose ou migração. | configuração/asset | base |
| `infra/migrations/env.py` | infra | Infraestrutura, imagem, compose ou migração. | implementado | base |
| `infra/migrations/README.md` | infra | Infraestrutura, imagem, compose ou migração. | documentação | base |
| `infra/migrations/script.py.mako` | infra | Infraestrutura, imagem, compose ou migração. | documentação | base |
| `infra/migrations/versions/0001_initial.py` | infra | Infraestrutura, imagem, compose ou migração. | implementado | base |
| `packages/cli/pyproject.toml` | package:cli | Configura workspace, pacote ou dependências Python. | configuração/asset | CLI NAF/NAPSE |
| `packages/cli/README.md` | package:cli | CLI dev/local/CI sobre o mesmo core. | documentação | CLI NAF/NAPSE |
| `packages/cli/src/naf_cli/__init__.py` | package:cli | CLI dev/local/CI sobre o mesmo core. | implementado | CLI NAF/NAPSE |
| `packages/cli/src/naf_cli/__main__.py` | package:cli | CLI dev/local/CI sobre o mesmo core. | implementado | CLI NAF/NAPSE |
| `packages/cli/src/naf_cli/main.py` | package:cli | CLI dev/local/CI sobre o mesmo core. | implementado | CLI NAF/NAPSE |
| `packages/connectors/pyproject.toml` | package:connectors | Configura workspace, pacote ou dependências Python. | configuração/asset | base |
| `packages/connectors/README.md` | package:connectors | Documento ou arquivo de suporte do repositório. | documentação | base |
| `packages/connectors/src/naf_connectors/__init__.py` | package:connectors | Documento ou arquivo de suporte do repositório. | implementado | base |
| `packages/connectors/src/naf_connectors/registry.py` | package:connectors | Documento ou arquivo de suporte do repositório. | implementado | base |
| `packages/core/pyproject.toml` | package:core | Configura workspace, pacote ou dependências Python. | configuração/asset | core/runtime |
| `packages/core/README.md` | package:core | Core do framework: contratos, runtime e serviços. | documentação | core/runtime |
| `packages/core/src/naf_sdk/__init__.py` | package:core | Core do framework: contratos, runtime e serviços. | implementado | core/runtime |
| `packages/core/src/naf_sdk/contracts/__init__.py` | package:core | Contratos canônicos compartilhados por API, MCP, CLI e frontend, incluindo chat. | implementado | core/runtime |
| `packages/core/src/naf_sdk/contracts/models.py` | package:core | Contratos canônicos compartilhados por API, MCP, CLI e frontend, incluindo chat. | implementado | core/runtime |
| `packages/core/src/naf_sdk/control_plane/__init__.py` | package:core | Read models F0 para workflows, agentes, evals, agenda, eventos/auditoria e chat. | implementado | core/runtime |
| `packages/core/src/naf_sdk/control_plane/catalog.py` | package:core | Read models F0 para workflows, agentes, evals, agenda, eventos/auditoria e chat. | implementado | core/runtime |
| `packages/core/src/naf_sdk/memory/__init__.py` | package:core | Interfaces e serviços de memória para Postgres, Redis, Qdrant e Neo4j. | implementado | core/runtime |
| `packages/core/src/naf_sdk/memory/services.py` | package:core | Interfaces e serviços de memória para Postgres, Redis, Qdrant e Neo4j. | implementado | core/runtime |
| `packages/core/src/naf_sdk/observability/__init__.py` | package:core | Core do framework: contratos, runtime e serviços. | implementado | core/runtime |
| `packages/core/src/naf_sdk/observability/trace.py` | package:core | Core do framework: contratos, runtime e serviços. | implementado | core/runtime |
| `packages/core/src/naf_sdk/runtime/__init__.py` | package:core | Runtime LangGraph e padrões de workflow. | implementado | core/runtime |
| `packages/core/src/naf_sdk/runtime/graph.py` | package:core | Runtime LangGraph e padrões de workflow. | implementado | core/runtime |
| `packages/core/src/naf_sdk/runtime/patterns.py` | package:core | Runtime LangGraph e padrões de workflow. | implementado | core/runtime |
| `packages/napse-core/pyproject.toml` | package:napse-core | Configura workspace, pacote ou dependências Python. | configuração/asset | base |
| `packages/napse-core/README.md` | package:napse-core | Documento ou arquivo de suporte do repositório. | documentação | base |
| `packages/napse-core/src/napse_core/__init__.py` | package:napse-core | Documento ou arquivo de suporte do repositório. | implementado | base |
| `packages/napse-core/src/napse_core/roles.py` | package:napse-core | Documento ou arquivo de suporte do repositório. | implementado | base |
| `packages/shared/pyproject.toml` | package:shared | Configura workspace, pacote ou dependências Python. | configuração/asset | base |
| `packages/shared/README.md` | package:shared | Documento ou arquivo de suporte do repositório. | documentação | base |
| `packages/shared/src/naf_shared/__init__.py` | package:shared | Documento ou arquivo de suporte do repositório. | implementado | base |
| `pyproject.toml` | repo-config | Configura workspace, pacote ou dependências Python. | configuração/asset | base |
| `README.md` | docs | Documento ou arquivo de suporte do repositório. | documentação | base |
| `tests/contract/README.md` | tests | Garante contratos compartilhados entre REST, MCP, CLI e core. | documentação | gates |
| `tests/contract/test_public_contracts.py` | tests | Garante contratos compartilhados entre REST, MCP, CLI e core. | implementado | gates |
| `tests/e2e/README.md` | tests | Documento ou arquivo de suporte do repositório. | documentação | gates |
| `tests/evals/README.md` | tests | Documento ou arquivo de suporte do repositório. | documentação | gates |
| `tests/integration/README.md` | tests | Documento ou arquivo de suporte do repositório. | documentação | gates |
| `tests/unit/README.md` | tests | Testes unitários do bootstrap e runtime. | documentação | gates |
| `tests/unit/test_api_contract_routes.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_apps.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_cli.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_connector_registry.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_control_plane_catalog.py` | tests | Testes unitários dos read models F0 de control plane. | implementado | gates |
| `tests/unit/test_contracts.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_graph.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_health.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_mcp_descriptors.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_memory_services.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_naf_sdk.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_napse_core_roles.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tests/unit/test_runtime_patterns.py` | tests | Testes unitários do bootstrap e runtime. | implementado | gates |
| `tools/ci/check_skill_choreography.py` | ci | Gate CI que aplica coreografia de skills, checkpoint e handoff no fluxo git. | implementado | CI/CD |
| `uv.lock` | repo-config | Documento ou arquivo de suporte do repositório. | configuração/asset | base |
