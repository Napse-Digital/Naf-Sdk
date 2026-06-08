"""FastAPI application factory."""

from fastapi import FastAPI

from naf_api.config import Settings
from naf_api.routes.contracts import router as contracts_router
from naf_api.routes.health import router as health_router
from naf_api.routes.memory import router as memory_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = settings or Settings()
    app = FastAPI(title=settings.app_name)
    app.state.settings = settings
    app.include_router(health_router)
    app.include_router(contracts_router)
    app.include_router(memory_router)
    return app
