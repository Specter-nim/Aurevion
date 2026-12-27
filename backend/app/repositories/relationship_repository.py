from datetime import datetime
from decimal import Decimal
import json
from typing import Any
from uuid import UUID


class RelationshipRepository:
    async def entities_exist_for_tenant(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        source_entity_id: UUID,
        target_entity_id: UUID,
    ) -> bool:
        count = await conn.fetchval(
            """
            SELECT COUNT(*)
            FROM core.entities
            WHERE tenant_id = $1
              AND id = ANY($2::uuid[])
              AND deleted_at IS NULL
            """,
            tenant_id,
            [source_entity_id, target_entity_id],
        )
        return int(count or 0) == 2

    async def create(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        source_entity_id: UUID,
        target_entity_id: UUID,
        relation_type: str,
        weight: Decimal,
        confidence: Decimal,
        risk_level: int,
        valid_from: datetime | None,
        valid_to: datetime | None,
        evidence_document_id: UUID | None,
        attributes: dict[str, Any],
        classification_level: int,
        acl_tags: list[str],
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO core.entity_relationships (
                tenant_id,
                source_entity_id,
                target_entity_id,
                relation_type,
                weight,
                confidence,
                risk_level,
                valid_from,
                valid_to,
                evidence_document_id,
                attributes,
                classification_level,
                acl_tags
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11::jsonb, $12, $13)
            RETURNING
                id,
                tenant_id,
                source_entity_id,
                target_entity_id,
                relation_type,
                weight,
                confidence,
                risk_level,
                valid_from,
                valid_to,
                evidence_document_id,
                attributes,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            """,
            tenant_id,
            source_entity_id,
            target_entity_id,
            relation_type,
            weight,
            confidence,
            risk_level,
            valid_from,
            valid_to,
            evidence_document_id,
            json.dumps(attributes),
            classification_level,
            acl_tags,
        )
        return self._row_to_dict(row)

    async def list_relationships(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        source_entity_id: UUID | None = None,
        target_entity_id: UUID | None = None,
        relation_type: str | None = None,
        risk_level: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1", "deleted_at IS NULL"]
        params: list[Any] = [tenant_id]

        if source_entity_id is not None:
            params.append(source_entity_id)
            conditions.append(f"source_entity_id = ${len(params)}")
        if target_entity_id is not None:
            params.append(target_entity_id)
            conditions.append(f"target_entity_id = ${len(params)}")
        if relation_type is not None:
            params.append(relation_type)
            conditions.append(f"relation_type = ${len(params)}")
        if risk_level is not None:
            params.append(risk_level)
            conditions.append(f"risk_level = ${len(params)}")

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM core.entity_relationships WHERE {where_clause}",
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
                source_entity_id,
                target_entity_id,
                relation_type,
                weight,
                confidence,
                risk_level,
                valid_from,
                valid_to,
                evidence_document_id,
                attributes,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            FROM core.entity_relationships
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${limit_idx} OFFSET ${offset_idx}
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows], int(total or 0)

    async def soft_delete(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        relationship_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            UPDATE core.entity_relationships
            SET deleted_at = NOW(), updated_at = NOW()
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            RETURNING
                id,
                tenant_id,
                source_entity_id,
                target_entity_id,
                relation_type,
                weight,
                confidence,
                risk_level,
                valid_from,
                valid_to,
                evidence_document_id,
                attributes,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            """,
            tenant_id,
            relationship_id,
        )
        return self._row_to_dict(row) if row is not None else None

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("attributes"), str):
            data["attributes"] = json.loads(data["attributes"])
        return data
