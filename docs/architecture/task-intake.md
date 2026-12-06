# NAF task intake — contract and safety boundary

## Purpose

Every request from chat, Napse Desktop or a future CLI enters through a side-effect-free preview before it becomes a GitHub Issue or Project #1 item.

## API

- `POST /v1/intake/preview`: accepts a structured mission proposal and returns normalized tasks, repository targets, dependency layers, delivery profile, PR disposition, quality gates, approvals and a canonical plan hash. It never writes to GitHub.
- `POST /v1/intake/commit`: requires the complete preview, its unchanged plan hash, an approval ID and an idempotency key. It delegates to an injected `IntakeCommitPort`. No adapter is enabled by default, so the endpoint returns unavailable rather than simulating success.

## Policy normalization

- Risk and target environment may raise the effective delivery profile; they cannot lower it.
- High/critical risk, strict delivery and production target require a reviewable PR.
- Production elevates to strict, requires QG5 and a production approval.
- Medium-risk work cannot stay on the rapid profile.
- Rapid low-risk tasks can be marked `auto_merge_eligible` when a PR exists, but `auto_merge_authorized` is always false in the preview. A separate grant must authorize it.
- Multi-repository dependencies are validated as an acyclic graph and grouped into topological parallel layers.

## Approval and commit boundary

The commit adapter must validate:
1. Authenticated local principal supplied by the Desktop trust boundary.
2. Approval record bound to the exact `preview_id`, `plan_hash`, repositories, action, policy version and expiry.
3. GitHub App access to every selected repository.
4. Write capability for Issues and Project #1.
5. Idempotency key and any partial prior commit.
6. All Issue creates and Project item additions, returning a partial result and warnings if a recoverable cross-system failure occurs.

The preview makes no claim that repository access or Project permissions were checked. Those checks belong to the actual commit adapter.

## Non-goals for this slice

No GitHub credentials, PATs, private keys, Project tokens, or external API clients are stored in NAF contracts. No real Issue or Project item is created until the authenticated commit adapter is supplied.
