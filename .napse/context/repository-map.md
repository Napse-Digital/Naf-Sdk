# Mapa do Repositório — NAF SDK

Gerado/atualizado por Codex em 2026-06-06. Este mapa deve mudar sempre que arquivos do repositório mudarem.

| Caminho | Camada | Função | Status | Relação |
|---|---|---|---|---|
| `.env.example` | root | Arquivo de suporte | suporte | base |
| `.github/workflows/ci.yml` | ci | Configuração estruturada | documentação | CI/CD |
| `.gitignore` | root | Arquivo de suporte | suporte | base |
| `.mcp.json` | root | Arquivo de suporte | suporte | base |
| `.napse/config.yaml` | harness/cache | Configuração estruturada | documentação | checkpoint/memória |
| `.napse/context/architecture.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/context/product.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/context/repository-map.md` | harness/cache | Inventário canônico do repositório | documentação | checkpoint/memória |
| `.napse/context/sources.yaml` | harness/cache | Registro de fontes vivas | documentação | checkpoint/memória |
| `.napse/decisions/README.md` | harness/cache | Documento local da camada | documentação | checkpoint/memória |
| `.napse/evals/agents/knowledge-management.yaml` | harness/cache | Configuração estruturada | documentação | checkpoint/memória |
| `.napse/evals/agents/README.md` | harness/cache | Documento local da camada | documentação | checkpoint/memória |
| `.napse/evals/README.md` | harness/cache | Documento local da camada | documentação | checkpoint/memória |
| `.napse/init.ps1` | harness/cache | Arquivo de suporte | suporte | checkpoint/memória |
| `.napse/init.sh` | harness/cache | Arquivo de suporte | suporte | checkpoint/memória |
| `.napse/memory/LEARNINGS.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/F0-agent-completion-rules.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/F0-backend-cli-mcp-ci-memory.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/F0-frontend-control-plane.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/M0.11-linear-reconcile.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/M0.12-state-sync.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/M0.13-harness-chavess-evals.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/M0.14-dynamic-workflows.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/missions/M0-bootstrap.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/progress.md` | harness/cache | Checkpoint de progresso | documentação | checkpoint/memória |
| `.napse/tasks/NAPSE-30.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/tasks/NAPSE-35.md` | harness/cache | Documentação/contexto | documentação | checkpoint/memória |
| `.napse/tasks/README.md` | harness/cache | Documento local da camada | documentação | checkpoint/memória |
| `AGENTS.md` | root | Documentação/contexto | documentação | base |
| `agents/knowledge-management/README.md` | agents | Documento local da camada | documentação | base |
| `apps/api/pyproject.toml` | app:api | Manifesto de pacote/workspace | infra | REST API |
| `apps/api/README.md` | app:api | Documento local da camada | documentação | REST API |
| `apps/api/src/naf_api/__init__.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/api/src/naf_api/app.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/api/src/naf_api/config.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/api/src/naf_api/routes/__init__.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/api/src/naf_api/routes/contracts.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/api/src/naf_api/routes/health.py` | app:api | Código Python da camada | implementado | REST API |
| `apps/mcp/pyproject.toml` | app:mcp | Manifesto de pacote/workspace | infra | MCP |
| `apps/mcp/README.md` | app:mcp | Documento local da camada | documentação | MCP |
| `apps/mcp/src/naf_mcp/__init__.py` | app:mcp | Código Python da camada | implementado | MCP |
| `apps/mcp/src/naf_mcp/server.py` | app:mcp | Código Python da camada | implementado | MCP |
| `apps/mcp/src/naf_mcp/tools.py` | app:mcp | Código Python da camada | implementado | MCP |
| `apps/worker/pyproject.toml` | app:worker | Manifesto de pacote/workspace | infra | base |
| `apps/worker/README.md` | app:worker | Documento local da camada | documentação | base |
| `apps/worker/src/naf_worker/__init__.py` | app:worker | Código Python da camada | implementado | base |
| `CLAUDE.md` | root | Documentação/contexto | documentação | base |
| `docs/adr/README.md` | docs | Documento local da camada | documentação | base |
| `docs/architecture/control-planes-report.md` | docs | Documentação/contexto | documentação | base |
| `docs/architecture/harness-chavess-audit.md` | docs | Documentação/contexto | documentação | base |
| `docs/architecture/naf-cli-control-plane.md` | docs | Documentação/contexto | documentação | base |
| `docs/architecture/naf-frontend-control-plane.md` | docs | Documentação/contexto | documentação | base |
| `docs/architecture/README.md` | docs | Documento local da camada | documentação | base |
| `docs/prompts/NAF_SDK_MASTER_PROMPT.md` | docs | Documentação/contexto | documentação | base |
| `docs/runbooks/README.md` | docs | Documento local da camada | documentação | base |
| `infra/ci/README.md` | infra | Documento local da camada | documentação | base |
| `infra/compose/.env.example` | infra | Arquivo de suporte | skeleton | base |
| `infra/compose/docker-compose.override.yml` | infra | Orquestração local/self-host | documentação | base |
| `infra/compose/docker-compose.yml` | infra | Orquestração local/self-host | documentação | base |
| `infra/compose/init-db/01-create-langfuse-db.sql` | infra | Arquivo de suporte | skeleton | base |
| `infra/compose/README.md` | infra | Documento local da camada | documentação | base |
| `infra/docker/Dockerfile.naf-api` | infra | Build containerizado | skeleton | base |
| `infra/docker/Dockerfile.naf-worker` | infra | Build containerizado | skeleton | base |
| `infra/docker/README.md` | infra | Documento local da camada | documentação | base |
| `infra/migrations/alembic.ini` | infra | Arquivo de suporte | skeleton | base |
| `infra/migrations/env.py` | infra | Código Python da camada | skeleton | base |
| `infra/migrations/README.md` | infra | Documento local da camada | documentação | base |
| `infra/migrations/script.py.mako` | infra | Arquivo de suporte | skeleton | base |
| `infra/migrations/versions/0001_initial.py` | infra | Código Python da camada | skeleton | base |
| `packages/cli/pyproject.toml` | package:cli | Manifesto de pacote/workspace | infra | CLI NAF |
| `packages/cli/README.md` | package:cli | Documento local da camada | documentação | CLI NAF |
| `packages/cli/src/naf_cli/__init__.py` | package:cli | Código Python da camada | implementado | CLI NAF |
| `packages/cli/src/naf_cli/__main__.py` | package:cli | Código Python da camada | implementado | CLI NAF |
| `packages/cli/src/naf_cli/main.py` | package:cli | Código Python da camada | implementado | CLI NAF |
| `packages/connectors/pyproject.toml` | package:connectors | Manifesto de pacote/workspace | infra | Tool/Connector |
| `packages/connectors/README.md` | package:connectors | Documento local da camada | documentação | Tool/Connector |
| `packages/connectors/src/naf_connectors/__init__.py` | package:connectors | Código Python da camada | implementado | Tool/Connector |
| `packages/connectors/src/naf_connectors/registry.py` | package:connectors | Código Python da camada | implementado | Tool/Connector |
| `packages/core/pyproject.toml` | package:core | Manifesto de pacote/workspace | infra | base |
| `packages/core/README.md` | package:core | Documento local da camada | documentação | base |
| `packages/core/src/naf_sdk/__init__.py` | package:core | Código Python da camada | implementado | base |
| `packages/core/src/naf_sdk/contracts/__init__.py` | package:core | Código Python da camada | implementado | contratos canônicos |
| `packages/core/src/naf_sdk/contracts/models.py` | package:core | Código Python da camada | implementado | contratos canônicos |
| `packages/core/src/naf_sdk/memory/__init__.py` | package:core | Código Python da camada | implementado | memória 4 stores |
| `packages/core/src/naf_sdk/memory/services.py` | package:core | Código Python da camada | implementado | memória 4 stores |
| `packages/core/src/naf_sdk/observability/__init__.py` | package:core | Código Python da camada | implementado | trace provider |
| `packages/core/src/naf_sdk/observability/trace.py` | package:core | Código Python da camada | implementado | trace provider |
| `packages/core/src/naf_sdk/runtime/__init__.py` | package:core | Código Python da camada | implementado | LangGraph runtime |
| `packages/core/src/naf_sdk/runtime/graph.py` | package:core | Código Python da camada | implementado | LangGraph runtime |
| `packages/core/src/naf_sdk/runtime/patterns.py` | package:core | Código Python da camada | implementado | LangGraph runtime |
| `packages/napse-core/pyproject.toml` | package:napse-core | Manifesto de pacote/workspace | infra | base |
| `packages/napse-core/README.md` | package:napse-core | Documento local da camada | documentação | base |
| `packages/napse-core/src/napse_core/__init__.py` | package:napse-core | Código Python da camada | implementado | base |
| `packages/napse-core/src/napse_core/roles.py` | package:napse-core | Código Python da camada | implementado | base |
| `packages/shared/pyproject.toml` | package:shared | Manifesto de pacote/workspace | infra | base |
| `packages/shared/README.md` | package:shared | Documento local da camada | documentação | base |
| `packages/shared/src/naf_shared/__init__.py` | package:shared | Código Python da camada | implementado | base |
| `pyproject.toml` | root | Manifesto de pacote/workspace | infra | base |
| `README.md` | root | Documento local da camada | documentação | base |
| `tests/contract/README.md` | tests | Documento local da camada | documentação | gate contract |
| `tests/contract/test_public_contracts.py` | tests | Código Python da camada | implementado | gate contract |
| `tests/e2e/README.md` | tests | Documento local da camada | documentação | base |
| `tests/evals/README.md` | tests | Documento local da camada | documentação | base |
| `tests/integration/README.md` | tests | Documento local da camada | documentação | base |
| `tests/unit/README.md` | tests | Documento local da camada | documentação | gate unit |
| `tests/unit/test_api_contract_routes.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_apps.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_cli.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_connector_registry.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_contracts.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_graph.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_health.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_mcp_descriptors.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_memory_services.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_naf_sdk.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_napse_core_roles.py` | tests | Código Python da camada | implementado | gate unit |
| `tests/unit/test_runtime_patterns.py` | tests | Código Python da camada | implementado | gate unit |
| `uv.lock` | root | Arquivo de suporte | infra | base |
