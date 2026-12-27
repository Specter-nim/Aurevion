from datetime import datetime
import json
from typing import Any
from uuid import UUID


class GraphRepository:
    async def root_exists(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        root_entity_id: UUID,
        only_active: bool = True,
    ) -> dict[str, Any] | None:
        active_clause = "AND deleted_at IS NULL AND status = 'active'" if only_active else ""
        row = await conn.fetchrow(
            f"""
            SELECT
                id,
                entity_type,
                canonical_name,
                risk_level,
                status,
                classification_level,
                attributes
            FROM core.entities
            WHERE tenant_id = $1 AND id = $2 {active_clause}
            """,
            tenant_id,
            root_entity_id,
        )
        if row is None:
            return None
        data = dict(row)
        if isinstance(data.get("attributes"), str):
            data["attributes"] = json.loads(data["attributes"])
        return data

    async def traverse(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        root_entity_id: UUID,
        max_depth: int,
        max_nodes: int,
        direction: str,
        rel_types: list[str] | None,
        risk_levels: list[int] | None,
        only_active: bool,
        as_of: datetime | None,
    ) -> dict[str, Any]:
        await conn.execute("SELECT set_config('statement_timeout', '5000ms', true)")

        edge_conditions = ["r.tenant_id = $1", "es.tenant_id = $1", "et.tenant_id = $1"]
        params: list[Any] = [tenant_id, root_entity_id, max_depth]

        if only_active:
            edge_conditions.append("r.deleted_at IS NULL")
            edge_conditions.append("es.deleted_at IS NULL AND es.status = 'active'")
            edge_conditions.append("et.deleted_at IS NULL AND et.status = 'active'")
        if rel_types:
            params.append(rel_types)
            edge_conditions.append(f"r.relation_type = ANY(${len(params)}::varchar[])")
        if risk_levels:
            params.append(risk_levels)
            edge_conditions.append(f"r.risk_level = ANY(${len(params)}::smallint[])")
        if as_of is not None:
            params.append(as_of)
            idx = len(params)
            edge_conditions.append(
                f"(r.valid_from IS NULL OR r.valid_from <= ${idx}) AND (r.valid_to IS NULL OR r.valid_to >= ${idx})"
            )

        edge_where = " AND ".join(edge_conditions)

        if direction == "outbound":
            directed_sql = """
                SELECT
                    id AS edge_id,
                    source_entity_id AS from_id,
                    target_entity_id AS to_id,
                    source_entity_id,
                    target_entity_id,
                    relation_type,
                    risk_level,
                    weight
                FROM filtered_edges
            """
        elif direction == "inbound":
            directed_sql = """
                SELECT
                    id AS edge_id,
                    target_entity_id AS from_id,
                    source_entity_id AS to_id,
                    source_entity_id,
                    target_entity_id,
                    relation_type,
                    risk_level,
                    weight
                FROM filtered_edges
            """
        else:
            directed_sql = """
                SELECT
                    id AS edge_id,
                    source_entity_id AS from_id,
                    target_entity_id AS to_id,
                    source_entity_id,
                    target_entity_id,
                    relation_type,
                    risk_level,
                    weight
                FROM filtered_edges
                UNION ALL
                SELECT
                    id AS edge_id,
                    target_entity_id AS from_id,
                    source_entity_id AS to_id,
                    source_entity_id,
                    target_entity_id,
                    relation_type,
                    risk_level,
                    weight
                FROM filtered_edges
            """

        cte_prefix = f"""
            WITH RECURSIVE filtered_edges AS (
                SELECT
                    r.id,
                    r.source_entity_id,
                    r.target_entity_id,
                    r.relation_type,
                    r.risk_level,
                    r.weight
                FROM core.entity_relationships r
                JOIN core.entities es ON es.id = r.source_entity_id
                JOIN core.entities et ON et.id = r.target_entity_id
                WHERE {edge_where}
            ),
            directed_edges AS (
                {directed_sql}
            ),
            walk(
                current_id,
                edge_id,
                source_entity_id,
                target_entity_id,
                relation_type,
                risk_level,
                weight,
                depth
            ) AS (
                SELECT
                    $2::uuid,
                    NULL::uuid,
                    NULL::uuid,
                    NULL::uuid,
                    NULL::varchar(64),
                    NULL::smallint,
                    NULL::numeric(4,3),
                    0
                UNION ALL
                SELECT
                    de.to_id,
                    de.edge_id,
                    de.source_entity_id,
                    de.target_entity_id,
                    de.relation_type,
                    de.risk_level,
                    de.weight,
                    w.depth + 1
                FROM walk w
                JOIN directed_edges de ON de.from_id = w.current_id
                WHERE w.depth < $3
            ) CYCLE current_id SET is_cycle USING path
        """

        params_with_limit = [*params, max_nodes + 1]
        limit_idx = len(params_with_limit)

        node_rows = await conn.fetch(
            f"""
            {cte_prefix}
            , node_depths AS (
                SELECT current_id, MIN(depth) AS depth
                FROM walk
                GROUP BY current_id
            )
            SELECT
                e.id,
                e.entity_type,
                e.canonical_name,
                e.risk_level,
                e.status,
                e.classification_level,
                e.attributes,
                nd.depth
            FROM node_depths nd
            JOIN core.entities e ON e.id = nd.current_id AND e.tenant_id = $1
            ORDER BY nd.depth ASC, e.id ASC
            LIMIT ${limit_idx}
            """,
            *params_with_limit,
        )

        truncated = len(node_rows) > max_nodes
        trimmed_nodes = node_rows[:max_nodes]
        nodes: list[dict[str, Any]] = []
        allowed_node_ids: set[UUID] = set()
        for row in trimmed_nodes:
            item = dict(row)
            if isinstance(item.get("attributes"), str):
                item["attributes"] = json.loads(item["attributes"])
            nodes.append(item)
            allowed_node_ids.add(item["id"])

        edge_rows = await conn.fetch(
            f"""
            {cte_prefix}
            SELECT
                edge_id AS id,
                source_entity_id,
                target_entity_id,
                relation_type,
                risk_level,
                weight,
                MIN(depth) AS depth,
                BOOL_OR(is_cycle) AS has_cycle
            FROM walk
            WHERE edge_id IS NOT NULL
            GROUP BY edge_id, source_entity_id, target_entity_id, relation_type, risk_level, weight
            ORDER BY MIN(depth) ASC, edge_id ASC
            """,
            *params,
        )

        cycles_detected = 0
        edges: list[dict[str, Any]] = []
        for row in edge_rows:
            if row["has_cycle"]:
                cycles_detected += 1
            if row["source_entity_id"] in allowed_node_ids and row["target_entity_id"] in allowed_node_ids:
                edges.append(
                    {
                        "id": row["id"],
                        "source_entity_id": row["source_entity_id"],
                        "target_entity_id": row["target_entity_id"],
                        "relation_type": row["relation_type"],
                        "risk_level": row["risk_level"],
                        "weight": row["weight"],
                        "depth": row["depth"],
                    }
                )

        depth_reached = max((n["depth"] for n in nodes), default=0)
        return {
            "nodes": nodes,
            "edges": edges,
            "cycles_detected": cycles_detected,
            "depth_reached": depth_reached,
            "truncated": truncated,
        }
