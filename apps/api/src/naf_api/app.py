"""FastAPI application factory."""

from fastapi import FastAPI

from naf_api.config import Settings
from naf_api.routes.contracts import router as contracts_router
from naf_api.routes.health import router as health_router
from naf_api.routes.intake import IntakeCommitPort
from naf_api.routes.intake import router as intake_router
from naf_api.routes.memory import router as memory_router


def create_app(
    settings: Settings | None = None,
    *,
    intake_commit_port: IntakeCommitPort | None = None,
) -> FastAPI:
    """Create the API and inject optional privileged adapters at the boundary."""
    settings = settings or Settings()
    app = FastAPI(title=settings.app_name)
    app.state.settings = settings
    app.state.intake_commit_port = intake_commit_port
    app.include_router(health_router)
    app.include_router(contracts_router)
    app.include_router(intake_router)
    app.include_router(memory_router)
    return app
