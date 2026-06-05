"""naf-api — FastAPI adapter REST sobre o NAF SDK."""

__version__ = "0.0.0"

from naf_api.app import create_app

__all__ = ["__version__", "create_app"]
