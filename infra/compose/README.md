# infra/compose

Docker Compose files para desenvolvimento local e integração contínua.

- `docker-compose.yml` — stack base: NAF API, PostgreSQL, Redis, Qdrant, Neo4j, ClickHouse, armazenamento S3 compatível (SILO) e Langfuse.
- `docker-compose.override.yml` — overrides locais com bind mounts e hot reload.

O serviço de armazenamento mantém o nome de rede `minio` para preservar os endpoints S3 já configurados no Langfuse, mas usa as imagens mantidas pelo projeto PGSTY: `pgsty/silo` para o servidor e `pgsty/mc` para a inicialização do bucket. As duas imagens são fixadas na release `RELEASE.2026-11-12T00-00-00Z`; a imagem do servidor inclui o cliente e oferece o endpoint HTTP de healthcheck.

Variáveis sensíveis em `.env` (não commitado). Template em `.env.example`.

