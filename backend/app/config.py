"""Application configuration.

Settings are loaded from environment variables (and a local ``.env`` file).
The database defaults to a local SQLite file so a reviewer can run the project
with zero setup, but the assignment target is PostgreSQL — point
``DATABASE_URL`` at a Postgres instance (see ``.env.example`` /
``docker-compose.yml``) to use it.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Groq / LLM ---
    groq_api_key: str = ""
    # Primary model mandated by the assignment.
    groq_model: str = "gemma2-9b-it"
    # Kept available for heavier reasoning / comparison.
    groq_model_fallback: str = "llama-3.3-70b-versatile"

    # If no key is configured we fall back to a deterministic offline
    # extractor so the app still runs end-to-end during a demo.
    allow_offline_fallback: bool = True

    # --- Database ---
    # Example Postgres URL:
    #   postgresql+psycopg2://complaint:complaint@localhost:5432/complaints
    database_url: str = "sqlite:///./complaints.db"

    # --- CORS ---
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def groq_enabled(self) -> bool:
        return bool(self.groq_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
