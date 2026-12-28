from functools import lru_cache
import os
from pydantic import BaseModel, Field, model_validator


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
    auth_mode: str = Field(default="jwt")
    allow_dev_headers: bool = Field(default=True)
    allow_local_dev_auth_fallback: bool = Field(default=True)
    jwt_secret: str = Field(default="")
    jwt_issuer: str = Field(default="aurevion-api")
    jwt_audience: str = Field(default="aurevion-clients")
    jwt_access_ttl_minutes: int = Field(default=15, ge=1, le=1440)
    jwt_refresh_ttl_days: int = Field(default=7, ge=1, le=90)
    login_rate_limit_max: int = Field(default=5, ge=1, le=100)
    login_rate_limit_window_seconds: int = Field(default=60, ge=1, le=3600)
    max_request_body_bytes: int = Field(default=1_048_576, ge=1024, le=26_214_400)
    max_json_depth: int = Field(default=12, ge=2, le=64)
    default_tenant_slug: str = Field(default="default")
    embedding_provider: str = Field(default="deterministic")
    embedding_model: str = Field(default="nomic-embed-text")
    embedding_dimensions: int = Field(default=768, ge=64, le=4096)
    hnsw_ef_search: int = Field(default=80, ge=40, le=120)
    ai_mode: str = Field(default="local_disabled")
    allow_external_ai_api: bool = Field(default=False)
    llm_provider: str = Field(default="deterministic")
    ollama_base_url: str = Field(default="http://127.0.0.1:11434")
    ollama_embed_model: str = Field(default="nomic-embed-text")
    ollama_model: str = Field(default="llama3.1:8b")
    ollama_timeout_seconds: float = Field(default=120.0, ge=5.0, le=600.0)
    ollama_keep_alive: str = Field(default="10m")
    agent_max_steps: int = Field(default=5, ge=1, le=5)
    storage_root: str = Field(default="D:/Projects/AUREVION/data/storage")

    @model_validator(mode="after")
    def validate_security_invariants(self) -> "Settings":
        placeholder_markers = ("REPLACE_WITH_", "CHANGE_ME_")
        if self.env == "production":
            if self.allow_dev_headers or self.allow_local_dev_auth_fallback:
                raise ValueError("Dev headers and local auth fallback are forbidden in production")
            if len(self.jwt_secret) < 32:
                raise ValueError("AUREVION_JWT_SECRET must be at least 32 characters in production")
            if any(marker in self.jwt_secret for marker in placeholder_markers):
                raise ValueError("Placeholder AUREVION_JWT_SECRET is forbidden in production")
            if any(marker in self.database_url for marker in placeholder_markers):
                raise ValueError("Placeholder AUREVION_DATABASE_URL is forbidden in production")
        elif self.jwt_secret and len(self.jwt_secret) < 32:
            raise ValueError("AUREVION_JWT_SECRET must be at least 32 characters when set")
        return self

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
        env = os.getenv("AUREVION_ENV", "development").strip().lower()
        default_dev_headers = "false" if env == "production" else "true"
        return cls(
            env=env,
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
            auth_mode=os.getenv("AUREVION_AUTH_MODE", "jwt"),
            allow_dev_headers=os.getenv("AUREVION_ALLOW_DEV_HEADERS", default_dev_headers).lower()
            == "true",
            allow_local_dev_auth_fallback=os.getenv(
                "AUREVION_ALLOW_LOCAL_DEV_AUTH_FALLBACK", default_dev_headers
            ).lower()
            == "true",
            jwt_secret=os.getenv("AUREVION_JWT_SECRET", ""),
            jwt_issuer=os.getenv("AUREVION_JWT_ISSUER", "aurevion-api"),
            jwt_audience=os.getenv("AUREVION_JWT_AUDIENCE", "aurevion-clients"),
            jwt_access_ttl_minutes=int(os.getenv("AUREVION_JWT_ACCESS_TTL_MINUTES", "15")),
            jwt_refresh_ttl_days=int(os.getenv("AUREVION_JWT_REFRESH_TTL_DAYS", "7")),
            login_rate_limit_max=int(os.getenv("AUREVION_LOGIN_RATE_LIMIT_MAX", "5")),
            login_rate_limit_window_seconds=int(
                os.getenv("AUREVION_LOGIN_RATE_LIMIT_WINDOW_SECONDS", "60")
            ),
            max_request_body_bytes=int(os.getenv("AUREVION_MAX_REQUEST_BODY_BYTES", "1048576")),
            max_json_depth=int(os.getenv("AUREVION_MAX_JSON_DEPTH", "12")),
            default_tenant_slug=os.getenv("AUREVION_DEFAULT_TENANT_SLUG", "default"),
            embedding_provider=os.getenv("AUREVION_EMBEDDING_PROVIDER", "deterministic").strip().lower(),
            embedding_model=os.getenv("AUREVION_EMBEDDING_MODEL", "nomic-embed-text"),
            embedding_dimensions=int(os.getenv("AUREVION_EMBEDDING_DIMENSIONS", "768")),
            hnsw_ef_search=int(os.getenv("AUREVION_HNSW_EF_SEARCH", "80")),
            ai_mode=os.getenv("AUREVION_AI_MODE", "local_disabled"),
            allow_external_ai_api=os.getenv("AUREVION_ALLOW_EXTERNAL_AI_API", "false").lower()
            == "true",
            llm_provider=os.getenv("AUREVION_LLM_PROVIDER", "deterministic").strip().lower(),
            ollama_base_url=os.getenv("AUREVION_OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            ollama_embed_model=os.getenv("AUREVION_OLLAMA_EMBED_MODEL", "nomic-embed-text"),
            ollama_model=os.getenv("AUREVION_OLLAMA_MODEL", "llama3.1:8b"),
            ollama_timeout_seconds=float(os.getenv("AUREVION_OLLAMA_TIMEOUT_SECONDS", "120.0")),
            ollama_keep_alive=os.getenv("AUREVION_OLLAMA_KEEP_ALIVE", "10m"),
            agent_max_steps=int(os.getenv("AUREVION_AGENT_MAX_STEPS", "5")),
            storage_root=os.getenv("AUREVION_STORAGE_ROOT", "D:/Projects/AUREVION/data/storage"),
        )


@lru_cache
def get_settings() -> Settings:
    return Settings.from_env()
