"""Backend configuration loaded from environment variables."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    app_name: str = "VaidyaVoice"
    debug: bool = False

    # Sarvam AI
    sarvam_api_key: str = ""
    sarvam_base_url: str = "https://api.sarvam.ai"

    # Neo4j AuraDB
    neo4j_uri: str = ""
    neo4j_user: str = ""
    neo4j_password: str = ""

    # Redis (Render provides this on private network)
    redis_url: str = "redis://localhost:6379/0"

    # Render Workflows (auto-detected when deployed on Render)
    render_workflow_service: str = "vaidyavoice-workflow"

    # Postgres (for session logs — Render provides)
    database_url: str = "postgresql://localhost/vaidyavoice"

    # Google Maps (for emergency hospital finder)
    google_maps_api_key: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
