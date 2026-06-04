# infra/docker

Dockerfiles dos serviços do monorepo.

- `Dockerfile.naf-api`
- `Dockerfile.naf-mcp`
- `Dockerfile.naf-worker`

Imagens leves baseadas em `python:3.12-slim`. Multi-stage com `uv` para resolver deps offline.
