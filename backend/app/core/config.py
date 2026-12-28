from functools import lru_cache
import os
from pydantic import BaseModel, Field


class Settings(BaseModel):
    env: str = Field(default="development")
    app_name: str = Field(default="AUREVION")
    api_host: str = Field(default="127.0.0.1")
    api_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = Field(
        default="postgresql://aurevion_dev:CHANGE_ME_LOCAL_ONLY@127.0.0.1:5433/aurevion_dev"
    )
    db_pool_min_size: int = Field(default=2, ge=1, le=10)
    db_pool_max_size: int = Field(default=10, ge=2, le=20)
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://127.0.0.1:3000", "http://localhost:3000"]
    )
    allow_local_dev_auth_fallback: bool = Field(default=True)
    default_tenant_slug: str = Field(default="default")
    embedding_model: str = Field(default="nomic-embed-text")
    embedding_dimensions: int = Field(default=768, ge=64, le=4096)
    hnsw_ef_search: int = Field(default=80, ge=40, le=120)
    ai_mode: str = Field(default="local_disabled")
    allow_external_ai_api: bool = Field(default=False)
    llm_provider: str = Field(default="deterministic")
    ollama_base_url: str = Field(default="http://127.0.0.1:11434")
    ollama_model: str = Field(default="llama3.1:8b")
    agent_max_steps: int = Field(default=5, ge=1, le=5)
    storage_root: str = Field(default="D:/Projects/AUREVION/data/storage")

    @property
    def asyncpg_dsn(self) -> str:
        if self.database_url.startswith("postgresql+asyncpg://"):
            return self.database_url.replace("postgresql+asyncpg://", "postgresql://", 1)
        return self.database_url

    @classmethod
    def from_env(cls) -> "Settings":
        raw_origins = os.getenv(
            "AUREVION_CORS_ORIGINS",
            "http://127.0.0.1:3000,http://localhost:3000",
        )
        origins = [item.strip() for item in raw_origins.split(",") if item.strip()]
        return cls(
            env=os.getenv("AUREVION_ENV", "development"),
            app_name=os.getenv("AUREVION_APP_NAME", "AUREVION"),
            api_host=os.getenv("AUREVION_API_HOST", "127.0.0.1"),
            api_port=int(os.getenv("AUREVION_API_PORT", "8000")),
            database_url=os.getenv(
                "AUREVION_DATABASE_URL",
                "postgresql://aurevion_dev:CHANGE_ME_LOCAL_ONLY@127.0.0.1:5433/aurevion_dev",
            ),
            db_pool_min_size=int(os.getenv("AUREVION_DB_POOL_MIN_SIZE", "2")),
            db_pool_max_size=int(os.getenv("AUREVION_DB_POOL_MAX_SIZE", "10")),
            cors_origins=origins,
            allow_local_dev_auth_fallback=os.getenv(
                "AUREVION_ALLOW_LOCAL_DEV_AUTH_FALLBACK", "true"
            ).lower()
            == "true",
            default_tenant_slug=os.getenv("AUREVION_DEFAULT_TENANT_SLUG", "default"),
            embedding_model=os.getenv("AUREVION_EMBEDDING_MODEL", "nomic-embed-text"),
            embedding_dimensions=int(os.getenv("AUREVION_EMBEDDING_DIMENSIONS", "768")),
            hnsw_ef_search=int(os.getenv("AUREVION_HNSW_EF_SEARCH", "80")),
            ai_mode=os.getenv("AUREVION_AI_MODE", "local_disabled"),
            allow_external_ai_api=os.getenv("AUREVION_ALLOW_EXTERNAL_AI_API", "false").lower()
            == "true",
            llm_provider=os.getenv("AUREVION_LLM_PROVIDER", "deterministic"),
            ollama_base_url=os.getenv("AUREVION_OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            ollama_model=os.getenv("AUREVION_OLLAMA_MODEL", "llama3.1:8b"),
            agent_max_steps=int(os.getenv("AUREVION_AGENT_MAX_STEPS", "5")),
            storage_root=os.getenv("AUREVION_STORAGE_ROOT", "D:/Projects/AUREVION/data/storage"),
        )


@lru_cache
def get_settings() -> Settings:
    return Settings.from_env()
