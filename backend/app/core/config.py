from functools import lru_cache
import os
from pydantic import BaseModel, Field


class Settings(BaseModel):
    env: str = Field(default="development")
    app_name: str = Field(default="AUREVION")
    api_host: str = Field(default="127.0.0.1")
    api_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = Field(
        default="postgresql+asyncpg://aurevion_dev:CHANGE_ME_LOCAL_ONLY@127.0.0.1:5433/aurevion_dev"
    )
    default_tenant_slug: str = Field(default="default")
    embedding_model: str = Field(default="nomic-embed-text")
    embedding_dimensions: int = Field(default=768, ge=64, le=4096)
    hnsw_ef_search: int = Field(default=80, ge=40, le=120)
    ai_mode: str = Field(default="local_disabled")
    allow_external_ai_api: bool = Field(default=False)
    storage_root: str = Field(default="D:/Projects/AUREVION/data/storage")

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            env=os.getenv("AUREVION_ENV", "development"),
            app_name=os.getenv("AUREVION_APP_NAME", "AUREVION"),
            api_host=os.getenv("AUREVION_API_HOST", "127.0.0.1"),
            api_port=int(os.getenv("AUREVION_API_PORT", "8000")),
            database_url=os.getenv(
                "AUREVION_DATABASE_URL",
                "postgresql+asyncpg://aurevion_dev:CHANGE_ME_LOCAL_ONLY@127.0.0.1:5433/aurevion_dev",
            ),
            default_tenant_slug=os.getenv("AUREVION_DEFAULT_TENANT_SLUG", "default"),
            embedding_model=os.getenv("AUREVION_EMBEDDING_MODEL", "nomic-embed-text"),
            embedding_dimensions=int(os.getenv("AUREVION_EMBEDDING_DIMENSIONS", "768")),
            hnsw_ef_search=int(os.getenv("AUREVION_HNSW_EF_SEARCH", "80")),
            ai_mode=os.getenv("AUREVION_AI_MODE", "local_disabled"),
            allow_external_ai_api=os.getenv("AUREVION_ALLOW_EXTERNAL_AI_API", "false").lower() == "true",
            storage_root=os.getenv("AUREVION_STORAGE_ROOT", "D:/Projects/AUREVION/data/storage"),
        )


@lru_cache
def get_settings() -> Settings:
    return Settings.from_env()
