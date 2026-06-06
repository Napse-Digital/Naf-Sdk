# `apps/api` (`naf-api`)

Adapter REST fino sobre o NAF SDK. Endpoints `/v1/*` + `/health` + `/ready`.

## Endpoints planejados

| Método | Endpoint | Função |
|---|---|---|
| POST | `/v1/agents` | Cria agente |
| GET | `/v1/agents` | Lista agentes (por workspace) |
| POST | `/v1/sessions` | Abre sessão |
| POST | `/v1/sessions/{id}/messages` | Envia mensagem |
| POST | `/v1/workflows` | Cria workflow |
| POST | `/v1/workflows/{id}/run` | Executa workflow |
| GET | `/v1/workflows/{id}/runs/{runId}` | Consulta execução |
| POST | `/v1/skills` | Registra skill |
| GET | `/v1/memory/search` | Busca memória |
| GET | `/v1/events` | Auditoria/telemetria |
| GET | `/v1/status` | Status de fase/contratos para control planes |
| GET | `/v1/memory/backends` | Divisão planejada de memória |
| GET | `/v1/workflows/patterns` | Padrões LangGraph disponíveis |
| GET | `/v1/connectors` | Catálogo genérico de conectores |
| GET | `/health` `/ready` | Healthcheck |

## Status

🚧 F0 em andamento. A API expõe contratos e estado; regra central permanece no core.
