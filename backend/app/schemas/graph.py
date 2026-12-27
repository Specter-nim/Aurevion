from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class TraversalDirection(str, Enum):
    OUTBOUND = "outbound"
    INBOUND = "inbound"
    BOTH = "both"


class GraphTraverseRequest(BaseModel):
    root_entity_id: UUID
    max_depth: int = Field(default=3, ge=1, le=4)
    max_nodes: int = Field(default=200, ge=1, le=500)
    direction: TraversalDirection = TraversalDirection.OUTBOUND
    rel_types: list[str] | None = None
    risk_levels: list[int] | None = None
    only_active: bool = True
    as_of: datetime | None = None


class GraphNode(BaseModel):
    id: UUID
    entity_type: str
    canonical_name: str
    risk_level: int
    status: str
    classification_level: int
    depth: int
    attributes: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: UUID
    source_entity_id: UUID
    target_entity_id: UUID
    relation_type: str
    risk_level: int
    weight: Decimal
    depth: int


class GraphTraverseResponse(BaseModel):
    root_entity_id: UUID
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    cycles_detected: int = Field(ge=0)
    depth_reached: int = Field(ge=0)
    truncated: bool
    elapsed_ms: float = Field(ge=0.0)
