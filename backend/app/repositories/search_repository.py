import json
from typing import Any
from uuid import UUID

from app.providers.embeddings import format_pgvector


class SearchRepository:
    async def search_fts(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        query: str,
        lang: str,
        classification_level: int | None,
        entity_id: UUID | None,
        limit: int,
    ) -> list[dict[str, Any]]:
        conditions = ["d.tenant_id = $1", "d.deleted_at IS NULL"]
        params: list[Any] = [tenant_id, query]

        if lang == "spanish":
            match_expr = "d.fts_es @@ websearch_to_tsquery('spanish', $2)"
            rank_expr = "ts_rank_cd(d.fts_es, websearch_to_tsquery('spanish', $2))"
            conditions.append("d.language = 'spanish'")
        elif lang == "english":
            match_expr = "d.fts_en @@ websearch_to_tsquery('english', $2)"
            rank_expr = "ts_rank_cd(d.fts_en, websearch_to_tsquery('english', $2))"
            conditions.append("d.language = 'english'")
        else:
            match_expr = (
                "(d.fts_es @@ websearch_to_tsquery('spanish', $2) "
                "OR d.fts_en @@ websearch_to_tsquery('english', $2))"
            )
            rank_expr = (
                "GREATEST("
                "ts_rank_cd(d.fts_es, websearch_to_tsquery('spanish', $2)), "
                "ts_rank_cd(d.fts_en, websearch_to_tsquery('english', $2))"
                ")"
            )

        conditions.append(match_expr)

        if classification_level is not None:
            params.append(classification_level)
            conditions.append(f"d.classification_level <= ${len(params)}")
        if entity_id is not None:
            params.append(entity_id)
            idx = len(params)
            conditions.append(
                f"""EXISTS (
                    SELECT 1 FROM core.entity_relationships r
                    WHERE r.tenant_id = $1
                      AND r.evidence_document_id = d.id
                      AND r.deleted_at IS NULL
                      AND (r.source_entity_id = ${idx} OR r.target_entity_id = ${idx})
                )"""
            )

        params.append(limit)
        limit_idx = len(params)
        where_clause = " AND ".join(conditions)

        rows = await conn.fetch(
            f"""
            SELECT
                d.id AS document_id,
                d.title,
                d.language,
                d.classification_level,
                d.source_uri,
                d.metadata,
                LEFT(d.content, 240) AS snippet,
                {rank_expr}::double precision AS fts_score,
                d.created_at
            FROM docs.documents d
            WHERE {where_clause}
            ORDER BY fts_score DESC, d.created_at DESC
            LIMIT ${limit_idx}
            """,
            *params,
        )
        return [self._row_to_dict(row) for row in rows]

    async def search_semantic(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        query_vector: list[float],
        lang: str,
        classification_level: int | None,
        entity_id: UUID | None,
        model_name: str | None,
        ef_search: int,
        limit: int,
    ) -> list[dict[str, Any]]:
        await conn.execute("SELECT set_config('hnsw.ef_search', $1::text, true)", str(ef_search))

        vector_literal = format_pgvector(query_vector)
        conditions = ["e.tenant_id = $1", "d.tenant_id = $1", "d.deleted_at IS NULL"]
        params: list[Any] = [tenant_id, vector_literal]

        if lang in ("spanish", "english"):
            params.append(lang)
            conditions.append(f"d.language = ${len(params)}")
        if classification_level is not None:
            params.append(classification_level)
            conditions.append(f"d.classification_level <= ${len(params)}")
        if model_name is not None:
            params.append(model_name)
            conditions.append(f"e.model_name = ${len(params)}")
        if entity_id is not None:
            params.append(entity_id)
            idx = len(params)
            conditions.append(
                f"""EXISTS (
                    SELECT 1 FROM core.entity_relationships r
                    WHERE r.tenant_id = $1
                      AND r.evidence_document_id = d.id
                      AND r.deleted_at IS NULL
                      AND (r.source_entity_id = ${idx} OR r.target_entity_id = ${idx})
                )"""
            )

        candidate_limit = min(max(limit * 4, 20), 400)
        params.append(candidate_limit)
        limit_idx = len(params)
        where_clause = " AND ".join(conditions)

        rows = await conn.fetch(
            f"""
            WITH nearest AS (
                SELECT
                    d.id AS document_id,
                    d.title,
                    d.language,
                    d.classification_level,
                    d.source_uri,
                    d.metadata,
                    LEFT(e.chunk_text, 240) AS snippet,
                    (1.0 - (e.embedding <=> $2::vector(768)))::double precision AS vector_score,
                    d.created_at
                FROM docs.document_embeddings e
                JOIN docs.documents d ON d.id = e.document_id
                WHERE {where_clause}
                ORDER BY e.embedding <=> $2::vector(768) ASC
                LIMIT ${limit_idx}
            )
            SELECT DISTINCT ON (document_id)
                document_id,
                title,
                language,
                classification_level,
                source_uri,
                metadata,
                snippet,
                vector_score,
                created_at
            FROM nearest
            ORDER BY document_id, vector_score DESC
            """,
            *params,
        )
        items = [self._row_to_dict(row) for row in rows]
        items.sort(key=lambda item: float(item["vector_score"]), reverse=True)
        return items[:limit]

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        data = dict(row)
        if isinstance(data.get("metadata"), str):
            data["metadata"] = json.loads(data["metadata"])
        return data
