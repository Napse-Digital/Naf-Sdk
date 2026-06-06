"""Health and readiness endpoints."""

from fastapi import APIRouter

router = APIRouter(tags=["infra"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe — always returns ok if the process is up."""
    return {"status": "ok"}


@router.get("/ready")
async def ready() -> dict[str, object]:
    """Readiness probe — checks downstream dependencies.

    F1+: will check Postgres, Redis, Qdrant, Neo4j connections.
    """
    return {"status": "ready", "checks": {}}
