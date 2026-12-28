import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_backend_dockerfile_multi_stage_non_root_and_healthcheck() -> None:
    content = (ROOT / "deploy" / "Dockerfile.backend").read_text(encoding="utf-8")
    assert "FROM python:3.13-slim AS builder" in content
    assert "FROM python:3.13-slim AS runtime" in content
    assert "pyproject.toml" in content
    assert "tomllib" in content
    assert "USER aurevion" in content
    assert "HEALTHCHECK" in content
    assert "http://127.0.0.1:8000/health" in content


def test_frontend_dockerfile_multi_stage_pnpm_standalone_and_non_root() -> None:
    content = (ROOT / "deploy" / "Dockerfile.frontend").read_text(encoding="utf-8")
    assert "FROM node:22-alpine AS deps" in content
    assert "FROM node:22-alpine AS runtime" in content
    assert "pnpm" in content
    assert ".next/standalone" in content
    assert "USER nextjs" in content


def test_hybrid_compose_enforces_isolation_limits_and_no_hardcoded_secrets() -> None:
    content = (ROOT / "deploy" / "docker-compose.hybrid.yml").read_text(encoding="utf-8")
    required = [
        "pgvector/pgvector:1.0.0-pg17-trixie",
        "POSTGRES_USER: ${AUREVION_DB_ADMIN_USER:-aurevion_admin}",
        "POSTGRES_PASSWORD: ${AUREVION_DB_ADMIN_PASSWORD:?Set AUREVION_DB_ADMIN_PASSWORD}",
        "AUREVION_APP_DB_PASSWORD: ${AUREVION_APP_DB_PASSWORD:?Set AUREVION_APP_DB_PASSWORD}",
        "01_initial_schema.sql:ro",
        "02_auth_and_rls.sql:ro",
        "03_init_app_role.sh:ro",
        "AUREVION_ENV: production",
        "AUREVION_AUTH_MODE: jwt",
        "AUREVION_ALLOW_DEV_HEADERS: \"false\"",
        "AUREVION_ALLOW_LOCAL_DEV_AUTH_FALLBACK: \"false\"",
        "AUREVION_JWT_SECRET: ${AUREVION_JWT_SECRET:?Set AUREVION_JWT_SECRET}",
        "internal: true",
        "mem_limit:",
        "cpus:",
        "wal_level=replica",
    ]
    for fragment in required:
        assert fragment in content, f"Missing hybrid compose fragment: {fragment}"
    assert "CHANGE_ME" not in content

    init_script = (ROOT / "deploy" / "init-app-role.sh").read_text(encoding="utf-8")
    assert "ALTER ROLE aurevion_app WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS" in init_script
    assert "\r\n" not in init_script


def test_nginx_and_backup_scripts_exist_with_security_controls() -> None:
    nginx = (ROOT / "deploy" / "nginx.conf.example").read_text(encoding="utf-8")
    assert "Strict-Transport-Security" in nginx
    assert "X-Content-Type-Options" in nginx
    assert "location /api/" in nginx
    assert "location /health" in nginx

    backup_script = (ROOT / "scripts" / "backup_postgres.ps1").read_text(encoding="utf-8")
    verify_script = (ROOT / "scripts" / "verify_backup.ps1").read_text(encoding="utf-8")
    assert "pg_dump" in backup_script
    assert "SHA256" in backup_script
    assert "D:\\Development\\Backups\\Aurevion" in backup_script
    assert "Get-FileHash" in verify_script

    pkg = json.loads((ROOT / "frontend" / "package.json").read_text(encoding="utf-8"))
    assert "next" in pkg["dependencies"]
    assert "react" in pkg["dependencies"]
    assert "typecheck" in pkg["scripts"]
