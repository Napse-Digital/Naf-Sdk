# tests/integration

Testes contra os serviços do Docker Compose (`infra/compose/`):

- Postgres + RLS.
- Redis.
- Qdrant.
- Neo4j.
- GoTrue.
- Langfuse.

Use a fixture `services_up` (a criar em F0) para garantir que o Compose subiu antes do teste.

Gate `pytest_integration` é obrigatório no CI.
