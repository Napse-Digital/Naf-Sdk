# NAF Intake ↔ Napse Desktop integration

**Status:** Desktop bridge migrated; NAF server endpoint not yet present in the current NAF main tree. Preview-only, not an execution or write integration.

## Flow

Renderer → typed `NapseBridge.intake.preview()` → allowlisted Electron IPC → Main validates the request with Zod → Main calls NAF `POST /v1/intake/preview` over loopback → Main validates the response contract → typed preview returned to Renderer.

The Renderer never receives the NAF endpoint configuration, process handles, or credentials. The IPC surface is a single typed preview command; it does not expose generic HTTP, arbitrary URLs, or generic IPC.

## Runtime endpoint

For local development, the bridge defaults to `http://127.0.0.1:8000`. Override with `NAPSE_NAF_API_URL` only when the endpoint remains loopback. Remote hosts, URL credentials, query strings, and fragments are rejected. The request has a 15-second timeout.

This fixed-port setting is an integration bootstrap only. Before production use, replace it with the NAF supervisor handshake: Main starts or attaches to the local NAF process, receives its dynamic port and ephemeral capability token over a private channel, and keeps both in Main memory. Do not expose the token to Renderer or persist it in settings.

## Scope and safety

- This bridge implements `POST /v1/intake/preview` only.
- It does not create GitHub Issues, Project #1 items, branches, PRs, or runs.
- The NAF `/commit` route remains unavailable unless a trusted commit adapter, authenticated principal, stored approval, repository authorization, and Project write capability are provided.
- Preview results explicitly retain `repository_access_status=not_checked` and `project_access_status=not_checked`.
- A successful HTTP response proves only that NAF returned a schema-valid preview; it is not evidence of approval or permission to execute.

## Next integration increments

1. NAF supervisor lifecycle and private dynamic-port/token handshake.
2. Persist preview + approval record in the Desktop Main/SQLite trust boundary.
3. GitHub App adapter for Issue creation and Project #1 item creation, with idempotent partial-failure recovery.
4. Mission execution endpoint and LangGraph run lifecycle.
