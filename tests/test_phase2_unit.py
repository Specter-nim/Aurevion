import asyncio
from datetime import datetime, timezone
from decimal import Decimal
import math
from typing import Any
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.providers.embeddings import DeterministicHashEmbeddingProvider
from app.services.search_service import fuse_rrf
from tests.test_api_v1_unit import (
    InMemoryAuditRepo,
    InMemoryDocumentRepo,
    InMemoryDB,
    auth_headers,
)


class InMemoryGraphRepo:
    def __init__(self, tenant_id: UUID, root_id: UUID, node_b: UUID, node_c: UUID) -> None:
        self.tenant_id = tenant_id
        self.root_id = root_id
        self.node_b = node_b
        self.node_c = node_c

    async def root_exists(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        root_entity_id: UUID,
        only_active: bool = True,
    ) -> dict[str, Any] | None:
        if tenant_id != self.tenant_id or root_entity_id != self.root_id:
            return None
        return {
            "id": self.root_id,
            "entity_type": "organization",
            "canonical_name": "Root Corp",
            "risk_level": 2,
            "status": "active",
            "classification_level": 2,
            "attributes": {},
        }

    async def traverse(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        return {
            "nodes": [
                {
                    "id": self.root_id,
                    "entity_type": "organization",
                    "canonical_name": "Root Corp",
                    "risk_level": 2,
                    "status": "active",
                    "classification_level": 2,
                    "depth": 0,
                    "attributes": {},
                },
                {
                    "id": self.node_b,
                    "entity_type": "supplier",
                    "canonical_name": "Supplier B",
                    "risk_level": 3,
                    "status": "active",
                    "classification_level": 2,
                    "depth": 1,
                    "attributes": {},
                },
                {
                    "id": self.node_c,
                    "entity_type": "beneficial_owner",
                    "canonical_name": "Owner C",
                    "risk_level": 2,
                    "status": "active",
                    "classification_level": 2,
                    "depth": 2,
                    "attributes": {},
                },
            ],
            "edges": [
                {
                    "id": uuid4(),
                    "source_entity_id": self.root_id,
                    "target_entity_id": self.node_b,
                    "relation_type": "SUPPLIES",
                    "risk_level": 3,
                    "weight": Decimal("0.900"),
                    "depth": 1,
                },
                {
                    "id": uuid4(),
                    "source_entity_id": self.node_b,
                    "target_entity_id": self.node_c,
                    "relation_type": "OWNS",
                    "risk_level": 2,
                    "weight": Decimal("0.800"),
                    "depth": 2,
                },
                {
                    "id": uuid4(),
                    "source_entity_id": self.node_c,
                    "target_entity_id": self.root_id,
                    "relation_type": "CONTROLS",
                    "risk_level": 3,
                    "weight": Decimal("0.700"),
                    "depth": 3,
                },
            ],
            "cycles_detected": 1,
            "depth_reached": 2,
            "truncated": False,
        }


class InMemoryEmbeddingRepo:
    def __init__(self) -> None:
        self.rows: dict[tuple[UUID, int, str, str], dict[str, Any]] = {}

    async def upsert_embedding(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        key = (
            kwargs["document_id"],
            kwargs["chunk_index"],
            kwargs["model_name"],
            kwargs["model_version"],
        )
        row = {
            "id": uuid4(),
            "tenant_id": kwargs["tenant_id"],
            "document_id": kwargs["document_id"],
            "chunk_index": kwargs["chunk_index"],
            "chunk_text": kwargs["chunk_text"],
            "source_locator": kwargs["source_locator"],
            "model_name": kwargs["model_name"],
            "model_version": kwargs["model_version"],
            "dimensions": len(kwargs["embedding"]),
            "classification_level": kwargs["classification_level"],
            "acl_tags": kwargs["acl_tags"],
            "created_at": datetime.now(timezone.utc),
        }
        self.rows[key] = row
        return row

    async def list_by_document(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        document_id: UUID,
        model_name: str | None = None,
    ) -> list[dict[str, Any]]:
        results = [
            row
            for row in self.rows.values()
            if row["tenant_id"] == tenant_id and row["document_id"] == document_id
        ]
        if model_name is not None:
            results = [row for row in results if row["model_name"] == model_name]
        return results


class InMemorySearchRepo:
    def __init__(self, tenant_id: UUID, doc_a: UUID, doc_b: UUID) -> None:
        self.tenant_id = tenant_id
        self.doc_a = doc_a
        self.doc_b = doc_b

    async def search_fts(self, conn: Any, *, tenant_id: UUID, **kwargs: Any) -> list[dict[str, Any]]:
        if tenant_id != self.tenant_id:
            return []
        return [
            {
                "document_id": self.doc_a,
                "title": "Informe Riesgo Proveedor",
                "language": "spanish",
                "classification_level": 2,
                "source_uri": None,
                "metadata": {},
                "snippet": "Riesgo alto de cumplimiento",
                "fts_score": 0.85,
                "created_at": datetime.now(timezone.utc),
            },
            {
                "document_id": self.doc_b,
                "title": "Compliance Screening Report",
                "language": "english",
                "classification_level": 2,
                "source_uri": None,
                "metadata": {},
                "snippet": "Sanctions review completed",
                "fts_score": 0.42,
                "created_at": datetime.now(timezone.utc),
            },
        ]

    async def search_semantic(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        if tenant_id != self.tenant_id:
            return []
        return [
            {
                "document_id": self.doc_b,
                "title": "Compliance Screening Report",
                "language": "english",
                "classification_level": 2,
                "source_uri": None,
                "metadata": {},
                "snippet": "Sanctions review completed",
                "vector_score": 0.94,
                "created_at": datetime.now(timezone.utc),
            },
            {
                "document_id": self.doc_a,
                "title": "Informe Riesgo Proveedor",
                "language": "spanish",
                "classification_level": 2,
                "source_uri": None,
                "metadata": {},
                "snippet": "Riesgo alto de cumplimiento",
                "vector_score": 0.81,
                "created_at": datetime.now(timezone.utc),
            },
        ]


def test_deterministic_embedding_provider_768_l2_normalized() -> None:
    provider = DeterministicHashEmbeddingProvider()
    vec1 = asyncio.run(provider.embed_text("proveedor riesgo cumplimiento kyc"))
    vec2 = asyncio.run(provider.embed_text("proveedor riesgo cumplimiento kyc"))
    vec3 = asyncio.run(provider.embed_text("astronomia telescopio galaxia"))

    assert len(vec1) == 768
    assert vec1 == vec2
    norm = math.sqrt(sum(v * v for v in vec1))
    assert abs(norm - 1.0) < 1e-4

    sim_same = sum(a * b for a, b in zip(vec1, vec2))
    sim_diff = sum(a * b for a, b in zip(vec1, vec3))
    assert sim_same > 0.99
    assert sim_same > sim_diff


def test_rrf_fusion_math_and_ranking() -> None:
    doc1 = uuid4()
    doc2 = uuid4()
    doc3 = uuid4()

    fts_items = [
        {"document_id": doc1, "title": "D1", "language": "spanish", "classification_level": 1, "fts_score": 0.9},
        {"document_id": doc2, "title": "D2", "language": "spanish", "classification_level": 1, "fts_score": 0.5},
    ]
    sem_items = [
        {"document_id": doc2, "title": "D2", "language": "spanish", "classification_level": 1, "vector_score": 0.95},
        {"document_id": doc3, "title": "D3", "language": "english", "classification_level": 1, "vector_score": 0.80},
    ]

    fused = fuse_rrf(fts_items, sem_items, k=60, limit=10)
    assert fused[0]["document_id"] == doc2
    assert fused[0]["matched_modes"] == ["fts", "semantic"]
    expected_doc2 = round((1.0 / 62.0) + (1.0 / 61.0), 8)
    assert fused[0]["rrf_score"] == expected_doc2
    assert len(fused) == 3


def test_graph_and_search_api_contracts_and_guards() -> None:
    tenant_a = uuid4()
    tenant_b = uuid4()
    root_id = uuid4()
    node_b = uuid4()
    node_c = uuid4()
    doc_a = uuid4()
    doc_b = uuid4()

    doc_repo = InMemoryDocumentRepo()
    audit_repo = InMemoryAuditRepo()
    app = create_app(
        settings=Settings(),
        database=InMemoryDB(connected=True),
        document_repo=doc_repo,
        audit_repo=audit_repo,
        graph_repo=InMemoryGraphRepo(tenant_a, root_id, node_b, node_c),
        embedding_repo=InMemoryEmbeddingRepo(),
        search_repo=InMemorySearchRepo(tenant_a, doc_a, doc_b),
    )
    client = TestClient(app)

    bad_depth = client.post(
        "/api/v1/graph/traverse",
        headers=auth_headers(tenant_a),
        json={"root_entity_id": str(root_id), "max_depth": 5},
    )
    assert bad_depth.status_code == 422

    bad_nodes = client.post(
        "/api/v1/graph/traverse",
        headers=auth_headers(tenant_a),
        json={"root_entity_id": str(root_id), "max_nodes": 501},
    )
    assert bad_nodes.status_code == 422

    cross_tenant_graph = client.post(
        "/api/v1/graph/traverse",
        headers=auth_headers(tenant_b),
        json={"root_entity_id": str(root_id), "max_depth": 3},
    )
    assert cross_tenant_graph.status_code == 404

    ok_graph = client.post(
        "/api/v1/graph/traverse",
        headers=auth_headers(tenant_a),
        json={"root_entity_id": str(root_id), "max_depth": 4, "max_nodes": 200},
    )
    assert ok_graph.status_code == 200
    body = ok_graph.json()
    assert body["cycles_detected"] == 1
    assert len(body["nodes"]) == 3
    assert len(body["edges"]) == 3

    neigh = client.get(
        f"/api/v1/graph/entities/{root_id}/neighborhood",
        headers=auth_headers(tenant_a),
    )
    assert neigh.status_code == 200

    created_doc = client.post(
        "/api/v1/documents",
        headers=auth_headers(tenant_a),
        json={
            "title": "Evaluacion KYC Proveedor",
            "language": "spanish",
            "content": "Revision de debida diligencia y cumplimiento normativo.",
        },
    )
    assert created_doc.status_code == 201
    created_doc_id = created_doc.json()["id"]

    bad_emb = client.post(
        f"/api/v1/documents/{created_doc_id}/embeddings",
        headers=auth_headers(tenant_a),
        json={"chunk_index": 0, "embedding": [0.1] * 128},
    )
    assert bad_emb.status_code == 422

    ok_emb = client.post(
        f"/api/v1/documents/{created_doc_id}/embeddings",
        headers=auth_headers(tenant_a),
        json={"chunk_index": 0},
    )
    assert ok_emb.status_code == 201
    assert ok_emb.json()["dimensions"] == 768

    list_emb = client.get(
        f"/api/v1/documents/{created_doc_id}/embeddings",
        headers=auth_headers(tenant_a),
    )
    assert list_emb.status_code == 200
    assert len(list_emb.json()) == 1

    bad_ef = client.post(
        "/api/v1/search/semantic",
        headers=auth_headers(tenant_a),
        json={"query": "compliance", "ef_search": 20},
    )
    assert bad_ef.status_code == 422

    fts_resp = client.post(
        "/api/v1/search/fts",
        headers=auth_headers(tenant_a),
        json={"query": "cumplimiento", "lang": "spanish"},
    )
    assert fts_resp.status_code == 200
    assert fts_resp.json()["total"] == 2

    sem_resp = client.post(
        "/api/v1/search/semantic",
        headers=auth_headers(tenant_a),
        json={"query": "sanctions compliance", "ef_search": 80},
    )
    assert sem_resp.status_code == 200
    assert sem_resp.json()["ef_search"] == 80

    hyb_resp = client.post(
        "/api/v1/search/hybrid",
        headers=auth_headers(tenant_a),
        json={"query": "cumplimiento sanctions", "ef_search": 80, "rrf_k": 60},
    )
    assert hyb_resp.status_code == 200
    hyb_items = hyb_resp.json()["items"]
    assert len(hyb_items) == 2
    assert hyb_items[0]["rrf_score"] is not None
    assert set(hyb_items[0]["matched_modes"]) == {"fts", "semantic"}

    hyb_other = client.post(
        "/api/v1/search/hybrid",
        headers=auth_headers(tenant_b),
        json={"query": "cumplimiento"},
    )
    assert hyb_other.status_code == 200
    assert hyb_other.json()["total"] == 0
