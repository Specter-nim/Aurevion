from app.core.config import Settings


def test_default_settings_security_and_architecture_constraints() -> None:
    settings = Settings()
    assert settings.api_host == "127.0.0.1"
    assert settings.embedding_dimensions == 768
    assert 40 <= settings.hnsw_ef_search <= 120
    assert settings.allow_external_ai_api is False
    assert settings.ai_mode == "local_disabled"
    assert settings.default_tenant_slug == "default"
