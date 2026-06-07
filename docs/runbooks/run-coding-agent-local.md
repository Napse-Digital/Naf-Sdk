# Run Coding Agent Local

## Instalar

```powershell
uv sync --all-packages
```

## Variáveis opcionais

```powershell
$env:POSTGRES_DSN="postgresql://naf:naf@localhost:5432/naf"
$env:QDRANT_URL="http://localhost:6333"
$env:QDRANT_COLLECTION="naf_memory"
```

Sem essas variáveis, o agente usa fallback local.

## Rodar serviços locais

```powershell
docker compose --env-file .env.example -f infra/compose/docker-compose.yml up -d postgres redis qdrant neo4j
```

## Gerar entendimento e grafo do repo

```powershell
uv run naf understand repo
uv run naf graphify repo
```

## Indexar e buscar memória

```powershell
uv run naf memory index
uv run naf memory search "Graphify Qdrant"
```

## Executar missão

```powershell
uv run naf mission run .napse/missions/mission-001-coding-agent.yaml
```

## Rodar evals e policies

```powershell
uv run naf eval run
uv run naf policy check
uv run pytest tests/unit/test_coding_agent_graph.py -q
```

## Troubleshooting

- `missing policies`: verifique `.napse/policies/*.yaml`.
- `memory index missing`: rode `uv run naf memory index`.
- Qdrant indisponível: o grafo continua com fallback local; verifique
  `QDRANT_URL` apenas para retrieval vetorial.
- Postgres indisponível: use `InMemoryMemoryStore` local ou configure
  `POSTGRES_DSN`.
