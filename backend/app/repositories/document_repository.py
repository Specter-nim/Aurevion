import hashlib
import json
from typing import Any
from uuid import UUID


class DocumentRepository:
    async def create(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        title: str,
        source_uri: str | None,
        language: str,
        content: str,
        metadata: dict[str, Any],
        classification_level: int,
        acl_tags: list[str],
        sha256_hash: str | None = None,
    ) -> dict[str, Any]:
        digest = sha256_hash or hashlib.sha256(content.encode("utf-8")).hexdigest()
        row = await conn.fetchrow(
            """
            INSERT INTO docs.documents (
                tenant_id,
                title,
                source_uri,
                sha256_hash,
                language,
                content,
                metadata,
                classification_level,
                acl_tags
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8, $9)
            RETURNING
                id,
                tenant_id,
                title,
                source_uri,
                sha256_hash,
                language,
                content,
                metadata,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            """,
            tenant_id,
            title,
            source_uri,
            digest,
            language,
            content,
            json.dumps(metadata),
            classification_level,
            acl_tags,
        )
        return self._row_to_dict(row)

    async def get_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        document_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT
                id,
                tenant_id,
                title,
                source_uri,
                sha256_hash,
                language,
                content,
                metadata,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            FROM docs.documents
            WHERE tenant_id = $1 AND id = $2 AND deleted_at IS NULL
            """,
            tenant_id,
            document_id,
        )
        return self._row_to_dict(row) if row is not None else None

    async def list_documents(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        language: str | None = None,
        classification_level: int | None = None,
        search_query: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        conditions = ["tenant_id = $1", "deleted_at IS NULL"]
        params: list[Any] = [tenant_id]

        if language is not None:
            params.append(language)
            conditions.append(f"language = ${len(params)}")
        if classification_level is not None:
            params.append(classification_level)
            conditions.append(f"classification_level <= ${len(params)}")
        if search_query:
            params.append(search_query)
            idx = len(params)
            if language == "english":
                conditions.append(f"fts_en @@ plainto_tsquery('english', ${idx})")
            elif language == "spanish":
                conditions.append(f"fts_es @@ plainto_tsquery('spanish', ${idx})")
            else:
                conditions.append(
                    f"(fts_es @@ plainto_tsquery('spanish', ${idx}) OR fts_en @@ plainto_tsquery('english', ${idx}))"
                )

        where_clause = " AND ".join(conditions)
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM docs.documents WHERE {where_clause}",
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
                title,
                source_uri,
                sha256_hash,
                language,
                content,
                metadata,
                classification_level,
                acl_tags,
                created_at,
                updated_at,
                deleted_at
            FROM docs.documents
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
        if isinstance(data.get("metadata"), str):
            data["metadata"] = json.loads(data["metadata"])
        return data
