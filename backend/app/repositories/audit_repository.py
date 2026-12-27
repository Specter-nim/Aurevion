import json
from typing import Any
from uuid import UUID


class AuditRepository:
    async def insert_log(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        actor_type: str,
        actor_id: str,
        action: str,
        resource_type: str,
        resource_id: str | None,
        decision: str,
        correlation_id: str | None = None,
        delegated_by_user_id: str | None = None,
        context_json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        query = """
            INSERT INTO audit.audit_logs (
                tenant_id,
                actor_type,
                actor_id,
                delegated_by_user_id,
                action,
                resource_type,
                resource_id,
                decision,
                correlation_id,
                context_json
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10::jsonb)
            RETURNING
                id,
                tenant_id,
                actor_type,
                actor_id,
                delegated_by_user_id,
                action,
                resource_type,
                resource_id,
                decision,
                correlation_id,
                context_json,
                created_at
        """
        row = await conn.fetchrow(
            query,
            tenant_id,
            actor_type,
            actor_id,
            delegated_by_user_id,
            action,
            resource_type,
            resource_id,
            decision,
            correlation_id,
            json.dumps(context_json or {}),
        )
        return self._row_to_dict(row)

    async def list_logs(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        resource_id: str | None = None,
        actor_id: str | None = None,
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1"]
        params: list[Any] = [tenant_id]

        if resource_id is not None:
            params.append(resource_id)
            conditions.append(f"resource_id = ${len(params)}")
        if actor_id is not None:
            params.append(actor_id)
            conditions.append(f"actor_id = ${len(params)}")
        if action is not None:
            params.append(action)
            conditions.append(f"action = ${len(params)}")

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM audit.audit_logs WHERE {where_clause}",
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
                actor_type,
                actor_id,
                delegated_by_user_id,
                action,
                resource_type,
                resource_id,
                decision,
                correlation_id,
                context_json,
                created_at
            FROM audit.audit_logs
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${limit_idx} OFFSET ${offset_idx}
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows], int(total or 0)

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("context_json"), str):
            data["context_json"] = json.loads(data["context_json"])
        return data
