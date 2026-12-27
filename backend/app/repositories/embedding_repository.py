import json
from typing import Any
from uuid import UUID

from app.providers.embeddings import format_pgvector


class EmbeddingRepository:
    async def upsert_embedding(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        document_id: UUID,
        chunk_index: int,
        chunk_text: str,
        source_locator: dict[str, Any],
        model_name: str,
        model_version: str,
        embedding: list[float],
        classification_level: int,
        acl_tags: list[str],
    ) -> dict[str, Any]:
        vector_literal = format_pgvector(embedding)
        row = await conn.fetchrow(
            """
            INSERT INTO docs.document_embeddings (
                tenant_id,
                document_id,
                chunk_index,
                chunk_text,
                source_locator,
                model_name,
                model_version,
                embedding,
                classification_level,
                acl_tags
            )
            VALUES ($1, $2, $3, $4, $5::jsonb, $6, $7, $8::vector(768), $9, $10)
            ON CONFLICT (document_id, chunk_index, model_name, model_version)
            DO UPDATE SET
                chunk_text = EXCLUDED.chunk_text,
                source_locator = EXCLUDED.source_locator,
                embedding = EXCLUDED.embedding,
                classification_level = EXCLUDED.classification_level,
                acl_tags = EXCLUDED.acl_tags
            RETURNING
                id,
                tenant_id,
                document_id,
                chunk_index,
                chunk_text,
                source_locator,
                model_name,
                model_version,
                classification_level,
                acl_tags,
                created_at
            """,
            tenant_id,
            document_id,
            chunk_index,
            chunk_text,
            json.dumps(source_locator),
            model_name,
            model_version,
            vector_literal,
            classification_level,
            acl_tags,
        )
        return self._row_to_dict(row)

    async def list_by_document(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        document_id: UUID,
        model_name: str | None = None,
    ) -> list[dict[str, Any]]:
        conditions = ["tenant_id = $1", "document_id = $2"]
        params: list[Any] = [tenant_id, document_id]
        if model_name is not None:
            params.append(model_name)
            conditions.append(f"model_name = ${len(params)}")
        where_clause = " AND ".join(conditions)
        rows = await conn.fetch(
            f"""
            SELECT
                id,
                tenant_id,
                document_id,
                chunk_index,
                chunk_text,
                source_locator,
                model_name,
                model_version,
                classification_level,
                acl_tags,
                created_at
            FROM docs.document_embeddings
            WHERE {where_clause}
            ORDER BY chunk_index ASC, created_at DESC
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows]

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("source_locator"), str):
            data["source_locator"] = json.loads(data["source_locator"])
        data["dimensions"] = 768
        return data
