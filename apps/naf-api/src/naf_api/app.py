"""FastAPI application factory."""

from fastapi import FastAPI

from naf_api.config import Settings
from naf_api.routes.health import router as health_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = settings or Settings()
    app = FastAPI(title=settings.app_name)
    app.state.settings = settings
    app.include_router(health_router)
    return app
