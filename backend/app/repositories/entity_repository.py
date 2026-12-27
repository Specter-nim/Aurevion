import json
from typing import Any
from uuid import UUID


class EntityRepository:
    async def create(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_type: str,
        canonical_name: str,
        risk_level: int,
        classification_level: int,
        acl_tags: list[str],
        attributes: dict[str, Any],
    ) -> dict[str, Any]:
        query = """
            INSERT INTO core.entities (
                tenant_id,
                entity_type,
                canonical_name,
                risk_level,
                classification_level,
                acl_tags,
                attributes
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb)
            RETURNING
                id,
                tenant_id,
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                acl_tags,
                attributes,
                version,
                created_at,
                updated_at,
                deleted_at
        """
        row = await conn.fetchrow(
            query,
            tenant_id,
            entity_type,
            canonical_name,
            risk_level,
            classification_level,
            acl_tags,
            json.dumps(attributes),
        )
        return self._row_to_dict(row)

    async def get_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
        include_deleted: bool = False,
    ) -> dict[str, Any] | None:
        deleted_clause = "" if include_deleted else "AND deleted_at IS NULL"
        row = await conn.fetchrow(
            f"""
            SELECT
                id,
                tenant_id,
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                acl_tags,
                attributes,
                version,
                created_at,
                updated_at,
                deleted_at
            FROM core.entities
            WHERE tenant_id = $1 AND id = $2 {deleted_clause}
            """,
            tenant_id,
            entity_id,
        )
        return self._row_to_dict(row) if row is not None else None

    async def list_entities(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_type: str | None = None,
        risk_level: int | None = None,
        status: str | None = None,
        attributes_filter: dict[str, Any] | None = None,
        include_deleted: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1"]
        params: list[Any] = [tenant_id]

        if not include_deleted:
            conditions.append("deleted_at IS NULL")
        if entity_type is not None:
            params.append(entity_type)
            conditions.append(f"entity_type = ${len(params)}")
        if risk_level is not None:
            params.append(risk_level)
            conditions.append(f"risk_level = ${len(params)}")
        if status is not None:
            params.append(status)
            conditions.append(f"status = ${len(params)}")
        if attributes_filter:
            params.append(json.dumps(attributes_filter))
            conditions.append(f"attributes @> ${len(params)}::jsonb")

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM core.entities WHERE {where_clause}",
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
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                acl_tags,
                attributes,
                version,
                created_at,
                updated_at,
                deleted_at
            FROM core.entities
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${limit_idx} OFFSET ${offset_idx}
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows], int(total or 0)

    async def update(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        if not updates:
            return await self.get_by_id(conn, tenant_id=tenant_id, entity_id=entity_id)

        allowed = {
            "canonical_name",
            "risk_level",
            "status",
            "classification_level",
            "acl_tags",
            "attributes",
        }
        set_clauses: list[str] = []
        params: list[Any] = [tenant_id, entity_id]

        for key, value in updates.items():
            if key not in allowed:
                continue
            if key == "attributes":
                params.append(json.dumps(value))
                set_clauses.append(f"attributes = ${len(params)}::jsonb")
            else:
                params.append(value)
                set_clauses.append(f"{key} = ${len(params)}")

        if not set_clauses:
            return await self.get_by_id(conn, tenant_id=tenant_id, entity_id=entity_id)

        set_clauses.append("version = version + 1")
        set_clauses.append("updated_at = NOW()")
        set_sql = ", ".join(set_clauses)

        row = await conn.fetchrow(
            f"""
            UPDATE core.entities
            SET {set_sql}
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            RETURNING
                id,
                tenant_id,
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                acl_tags,
                attributes,
                version,
                created_at,
                updated_at,
                deleted_at
            """,
            *params,
        )
        return self._row_to_dict(row) if row is not None else None

    async def soft_delete(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            UPDATE core.entities
            SET status = 'archived', deleted_at = NOW(), updated_at = NOW(), version = version + 1
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            RETURNING
                id,
                tenant_id,
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                acl_tags,
                attributes,
                version,
                created_at,
                updated_at,
                deleted_at
            """,
            tenant_id,
            entity_id,
        )
        return self._row_to_dict(row) if row is not None else None

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("attributes"), str):
            data["attributes"] = json.loads(data["attributes"])
        return data
