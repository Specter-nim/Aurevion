import time
from typing import Any
from uuid import UUID

from app.core.errors import NotFoundError
from app.core.security import RequestContext
from app.repositories.graph_repository import GraphRepository
from app.schemas.graph import GraphTraverseRequest, TraversalDirection


class GraphService:
    def __init__(
        self,
        db: Any,
        graph_repo: GraphRepository | None = None,
    ) -> None:
        self._db = db
        self._graph_repo = graph_repo or GraphRepository()

    async def traverse(
        self,
        ctx: RequestContext,
        payload: GraphTraverseRequest,
    ) -> dict[str, Any]:
        started = time.perf_counter()
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            root = await self._graph_repo.root_exists(
                conn,
                tenant_id=ctx.tenant_id,
                root_entity_id=payload.root_entity_id,
                only_active=payload.only_active,
            )
            if root is None:
                raise NotFoundError("Root entity not found for active tenant")

            result = await self._graph_repo.traverse(
                conn,
                tenant_id=ctx.tenant_id,
                root_entity_id=payload.root_entity_id,
                max_depth=payload.max_depth,
                max_nodes=payload.max_nodes,
                direction=payload.direction.value,
                rel_types=payload.rel_types,
                risk_levels=payload.risk_levels,
                only_active=payload.only_active,
                as_of=payload.as_of,
            )

        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)
        return {
            "root_entity_id": payload.root_entity_id,
            "nodes": result["nodes"],
            "edges": result["edges"],
            "cycles_detected": result["cycles_detected"],
            "depth_reached": result["depth_reached"],
            "truncated": result["truncated"],
            "elapsed_ms": elapsed_ms,
        }

    async def neighborhood(
        self,
        ctx: RequestContext,
        entity_id: UUID,
        *,
        direction: TraversalDirection = TraversalDirection.BOTH,
        max_nodes: int = 100,
    ) -> dict[str, Any]:
        req = GraphTraverseRequest(
            root_entity_id=entity_id,
            max_depth=1,
            max_nodes=max_nodes,
            direction=direction,
        )
        return await self.traverse(ctx, req)
