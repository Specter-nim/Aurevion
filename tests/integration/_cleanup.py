from uuid import UUID


async def cleanup_test_tenants(dsn: str, tenant_ids: list[UUID]) -> None:
    import asyncpg

    if not tenant_ids:
        return
    conn = await asyncpg.connect(dsn)
    try:
        async with conn.transaction():
            for tid in tenant_ids:
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(tid))
                await conn.execute("DELETE FROM ai.agent_drafts WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM core.case_entities WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM core.entity_relationships WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM core.cases WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM docs.document_embeddings WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM docs.documents WHERE tenant_id = $1", tid)
                await conn.execute("DELETE FROM core.entities WHERE tenant_id = $1", tid)
                has_refresh = await conn.fetchval("SELECT to_regclass('core.refresh_tokens') IS NOT NULL")
                if has_refresh:
                    await conn.execute("DELETE FROM core.refresh_tokens WHERE tenant_id = $1", tid)
                has_users = await conn.fetchval("SELECT to_regclass('core.users') IS NOT NULL")
                if has_users:
                    await conn.execute("DELETE FROM core.users WHERE tenant_id = $1", tid)

            await conn.execute("ALTER TABLE audit.audit_logs DISABLE TRIGGER trg_audit_logs_no_update")
            try:
                for tid in tenant_ids:
                    await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(tid))
                    await conn.execute("DELETE FROM audit.audit_logs WHERE tenant_id = $1", tid)
            finally:
                await conn.execute("ALTER TABLE audit.audit_logs ENABLE TRIGGER trg_audit_logs_no_update")

            await conn.execute("DELETE FROM core.tenants WHERE id = ANY($1::uuid[])", tenant_ids)
    finally:
        await conn.close()
