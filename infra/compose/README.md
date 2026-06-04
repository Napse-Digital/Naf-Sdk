# infra/compose

Docker Compose files para dev e CI integration.

A serem materializados na F0:

- `docker-compose.yml` — stack base (api, postgres, redis, qdrant, neo4j, gotrue, langfuse).
- `docker-compose.override.yml` — overrides locais (volumes, portas).
- `docker-compose.ci.yml` — versão headless para o CI integration job.

Variáveis sensíveis em `.env` (não commitado). Template em `.env.example`.
