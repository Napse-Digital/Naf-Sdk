"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """NAF API configuration. All fields can be overridden via NAF_ env vars."""

    app_name: str = "naf-api"
    debug: bool = False
    database_url: str = "postgresql://naf:naf@localhost:5432/naf"
    redis_url: str = "redis://localhost:6379/0"
    qdrant_url: str = "http://localhost:6333"
    neo4j_url: str = "bolt://localhost:7687"

    model_config = {"env_prefix": "NAF_"}
