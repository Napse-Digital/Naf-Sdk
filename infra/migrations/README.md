# infra/migrations

Migrations do Postgres. Tooling a definir na F1 (candidatos: Alembic, sqlx-migrate).

**Regras**:

- Toda migration é idempotente (gate `migrations_compose_langfuse`).
- RLS aplicada por workspace_id desde a migration 0001 (gate `rls_tenant_isolation`).
- ADRs em `docs/adr/` quando uma migration mudar o contrato de uma entidade.
