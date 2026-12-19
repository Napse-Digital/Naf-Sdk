# Workflow persistence — F4.4 Task 4.1

## Storage boundaries

The workflow business ledger and LangGraph execution checkpoints are separate persistence surfaces in the existing PostgreSQL database.

- `naf_workflow_runs` and `naf_workflow_step_runs` are NAF-owned domain tables, managed by Alembic migrations 0005 and 0006.
- `checkpoints`, `checkpoint_blobs`, and `checkpoint_writes` are saver-owned tables created by `PostgresSaver.setup()` from migration 0006.
- `checkpoint_migrations` is the saver-owned schema version table. Runtime roles receive no access to it and no DDL privileges.
- `naf_events` remains the only business event store. Workflow persistence reuses `PostgresEventStore`; no parallel event ledger is introduced.
- Long-term `MemoryItems` remain separate and are not workflow checkpoints.

## Tenant identity and access

`tenant_id` stays at the authenticated runtime/store boundary; it is not copied into the public `WorkflowRun` or `WorkflowStepRun` contracts and is never accepted from workflow input.

Each Postgres store sets `app.tenant_id` on its connection and applies an optional restricted role. Ledger tables have ENABLE + FORCE RLS with tenant equality policies.

The LangGraph `thread_id` is derived from the ID of a `WorkflowRun` already visible to the requested tenant. It is not accepted as an arbitrary client-supplied identifier. The three saver content tables have ENABLE + FORCE RLS policies requiring a visible parent `naf_workflow_runs` row whose ID equals `thread_id` and whose tenant matches `app.tenant_id`.

The saver schema bootstrap runs with the administrative/migration DSN. Runtime access is limited to content-table DML; `checkpoint_migrations` and DDL remain unavailable to runtime roles. PostgreSQL integration tests exercise the saver with `NOSUPERUSER NOBYPASSRLS`.

## Transactions and failure boundaries

For domain state and business events, `PostgresWorkflowRunStore.transaction()` opens one tenant-bound transaction. Pass that connection to `save_run(..., connection=...)`, `save_step_run(..., connection=...)`, and `PostgresEventStore.append_in_transaction(event, connection)` to commit or roll back the run, steps, and corresponding event together.

The LangGraph saver currently owns a separate connection/session. Its checkpoint commits are therefore **not atomic with** the ledger/event transaction. The caller must persist the run identity before opening the checkpoint session and treat checkpoint failure/recovery as a separate execution boundary. Checkpoint references in StepRun identify the run/thread namespace; they do not imply a cross-store transaction.

## Serialization and redaction

- The saver uses LangGraph `JsonPlusSerializer` with its built-in MessagePack safe-type allowlist and `pickle_fallback=False`.
- `SafeWorkflowCheckpointSerializer` rejects sensitive field names recursively in mappings, sequences, and Pydantic models before checkpoint serialization. The denylist includes password, secret, token, authorization, cookie, credential, API key and private key fragments.
- `WorkflowRun` and `WorkflowStepRun` keep their existing recursive sensitive-key validation for output/error payloads.
- These checks are schema/key guards, not secret detection. Producers must redact secret values before they enter state; opaque strings under innocuous field names cannot be reliably classified by a serializer. Persist only data that is already safe to retain.

## Retention

The current default is **indefinite retention** for workflow runs, step attempts, events, and checkpoints. There is no automatic TTL or scheduled purge in Task 4.1. Retention is explicit rather than silently deleting execution evidence.

A future tenant-admin retention/purge surface must coordinate deletion across `checkpoint_writes`, `checkpoint_blobs`, `checkpoints`, and the domain run/step rows; `naf_events` follows its own audit-retention policy. Until that surface exists, deletion is an operator-controlled database maintenance action and must not be performed by runtime agents or ordinary tenant-scoped workflow credentials.

## Migrations

- 0005 creates the tenant-aware run/step ledger, composite parent FK, positive attempt check, unique attempt identity and lookup indexes.
- 0006 invokes the saver-owned setup path, then applies RLS to the three saver content tables. It does not merge checkpoint tables into the ledger schema.

A downgrade of migration 0006 drops saver checkpoint history. Back up the checkpoint data before deliberately downgrading; the migration is not a data-preserving rollback.
