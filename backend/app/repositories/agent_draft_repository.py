import json
from typing import Any
from uuid import UUID


class AgentDraftRepository:
    async def create(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID | None,
        draft_type: str,
        payload: dict[str, Any],
        evidence_ids: list[UUID],
        requested_by: str,
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO ai.agent_drafts (
                tenant_id,
                case_id,
                draft_type,
                payload,
                evidence_ids,
                status,
                requested_by
            )
            VALUES ($1, $2, $3, $4::jsonb, $5::uuid[], 'pending_approval', $6)
            RETURNING
                id,
                tenant_id,
                case_id,
                draft_type,
                payload,
                evidence_ids,
                status,
                requested_by,
                reviewed_by,
                reviewed_at,
                created_at
            """,
            tenant_id,
            case_id,
            draft_type,
            json.dumps(payload, default=str),
            evidence_ids,
            requested_by,
        )
        return self._row_to_dict(row)

    async def get_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        draft_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT
                id,
                tenant_id,
                case_id,
                draft_type,
                payload,
                evidence_ids,
                status,
                requested_by,
                reviewed_by,
                reviewed_at,
                created_at
            FROM ai.agent_drafts
            WHERE tenant_id = $1 AND id = $2
            """,
            tenant_id,
            draft_id,
        )
        return self._row_to_dict(row) if row is not None else None

    async def list_drafts(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        status: str | None = None,
        draft_type: str | None = None,
        case_id: UUID | None = None,
        entity_id: UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1"]
        params: list[Any] = [tenant_id]

        if status is not None:
            normalized_status = "pending_approval" if status == "pending" else status
            params.append(normalized_status)
            conditions.append(f"status = ${len(params)}")
        if draft_type is not None:
            params.append(draft_type)
            conditions.append(f"draft_type = ${len(params)}")
        if case_id is not None:
            params.append(case_id)
            conditions.append(f"case_id = ${len(params)}")
        if entity_id is not None:
            params.append(str(entity_id))
            conditions.append(f"payload->>'entity_id' = ${len(params)}")

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM ai.agent_drafts WHERE {where_clause}",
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
                case_id,
                draft_type,
                payload,
                evidence_ids,
                status,
                requested_by,
                reviewed_by,
                reviewed_at,
                created_at
            FROM ai.agent_drafts
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${limit_idx} OFFSET ${offset_idx}
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows], int(total or 0)

    async def update_resolution(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        draft_id: UUID,
        new_status: str,
        reviewed_by: str,
        payload_patch: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        patch_json = json.dumps(payload_patch or {}, default=str)
        row = await conn.fetchrow(
            """
            UPDATE ai.agent_drafts
            SET
                status = $3,
                reviewed_by = $4,
                reviewed_at = NOW(),
                payload = payload || $5::jsonb
            WHERE tenant_id = $1 AND id = $2 AND status = 'pending_approval'
            RETURNING
                id,
                tenant_id,
                case_id,
                draft_type,
                payload,
                evidence_ids,
                status,
                requested_by,
                reviewed_by,
                reviewed_at,
                created_at
            """,
            tenant_id,
            draft_id,
            new_status,
            reviewed_by,
            patch_json,
        )
        return self._row_to_dict(row) if row is not None else None

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("payload"), str):
            data["payload"] = json.loads(data["payload"])
        return data
