# Missão F0 — Backend, CLI, MCP, CI e memória

Assinatura: Codex  
Branch: `codex/backend-cli-mcp-ci-memory`  
Lock: `.napse/locks/F0-backend-cli-mcp-ci-memory.lock`

## Escopo

- Migrar layout interno para `packages/{core,cli,connectors,shared,napse-core}` e `apps/{api,mcp,worker,web}`.
- Criar CLI `naf` com stdlib `argparse` e identidade `NAPSE` em `@`.
- Criar contratos e serviços core para divisão de memória nos quatro stores previstos.
- Criar registry genérico de conectores sem adapters concretos.
- Expor rotas API contract-first e descritores MCP derivados de operation IDs REST.
- Atualizar CI/CD com gates de branch, mapa e contrato REST/MCP.
- Atualizar `.napse/progress.md`, `.napse/context/sources.yaml` e mapa do repositório.

## Fora de escopo

- Frontend/control plane visual.
- Adapters concretos como WhatsApp/Evolution.
- Inclusão de stacks novas sem autorização.
- LangSmith adapter concreto antes de state-sync formal em Notion/Linear.

## Gates

- `uv sync --all-packages`
- `uv run ruff format --check .`
- `uv run ruff check .`
- `uv run pyright`
- `uv run pytest -q`
- `uv run pytest -m contract`
- coverage >= 80% nos arquivos alterados
- `git diff --check`

## Sincronização externa

Notion/Linear devem registrar branch, escopo, arquivos tocados e gates. Se o
MCP Notion/Linear não estiver disponível nesta sessão, registrar bloqueio em
`.napse/progress.md` e `.napse/context/sources.yaml`.
