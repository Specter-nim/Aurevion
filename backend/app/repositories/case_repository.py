from typing import Any
from uuid import UUID


class CaseRepository:
    async def create(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_code: str,
        title: str,
        description: str,
        priority: int,
        classification_level: int,
        acl_tags: list[str],
        created_by: str,
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO core.cases (
                tenant_id,
                case_code,
                title,
                description,
                priority,
                classification_level,
                acl_tags,
                created_by
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING
                id,
                tenant_id,
                case_code,
                title,
                description,
                status,
                priority,
                classification_level,
                acl_tags,
                created_by,
                created_at,
                updated_at,
                deleted_at
            """,
            tenant_id,
            case_code,
            title,
            description,
            priority,
            classification_level,
            acl_tags,
            created_by,
        )
        return dict(row)

    async def get_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT
                id,
                tenant_id,
                case_code,
                title,
                description,
                status,
                priority,
                classification_level,
                acl_tags,
                created_by,
                created_at,
                updated_at,
                deleted_at
            FROM core.cases
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            """,
            tenant_id,
            case_id,
        )
        return dict(row) if row is not None else None

    async def list_cases(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        status: str | None = None,
        priority: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1", "deleted_at IS NULL"]
        params: list[Any] = [tenant_id]

        if status is not None:
            params.append(status)
            conditions.append(f"status = ${len(params)}")
        if priority is not None:
            params.append(priority)
            conditions.append(f"priority = ${len(params)}")

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM core.cases WHERE {where_clause}",
            *params,
        )

        params.extend([limit, offset])
        limit_idx = len(params) - 1
        offset_idx = len(params)
        rows = await conn.fetch(
            f"""
            SELECT
                id,
                tenant_id,
                case_code,
                title,
                description,
                status,
                priority,
                classification_level,
                acl_tags,
                created_by,
                created_at,
                updated_at,
                deleted_at
            FROM core.cases
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${limit_idx} OFFSET ${offset_idx}
            """,
            *params,
        )
        return [dict(row) for row in rows], int(total or 0)

    async def update(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        allowed = {"title", "description", "status", "priority", "classification_level", "acl_tags"}
        set_clauses: list[str] = []
        params: list[Any] = [tenant_id, case_id]

        for key, value in updates.items():
            if key not in allowed:
                continue
            params.append(value)
            set_clauses.append(f"{key} = ${len(params)}")

        if not set_clauses:
            return await self.get_by_id(conn, tenant_id=tenant_id, case_id=case_id)

        set_clauses.append("updated_at = NOW()")
        set_sql = ", ".join(set_clauses)
        row = await conn.fetchrow(
            f"""
            UPDATE core.cases
            SET {set_sql}
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            RETURNING
                id,
                tenant_id,
                case_code,
                title,
                description,
                status,
                priority,
                classification_level,
                acl_tags,
                created_by,
                created_at,
                updated_at,
                deleted_at
            """,
            *params,
        )
        return dict(row) if row is not None else None

    async def link_entity(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        entity_id: UUID,
        role_in_case: str,
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO core.case_entities (tenant_id, case_id, entity_id, role_in_case)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (case_id, entity_id)
            DO UPDATE SET role_in_case = EXCLUDED.role_in_case
            RETURNING tenant_id, case_id, entity_id, role_in_case, added_at
            """,
            tenant_id,
            case_id,
            entity_id,
            role_in_case,
        )
        return dict(row)

    async def unlink_entity(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        entity_id: UUID,
    ) -> bool:
        result = await conn.execute(
            """
            DELETE FROM core.case_entities
            WHERE tenant_id = $1 AND case_id = $2 AND entity_id = $3
            """,
            tenant_id,
            case_id,
            entity_id,
        )
        return result.endswith("1")
