from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
from typing import Any, AsyncIterator
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


class FakeUniqueError(Exception):
    sqlstate = "23505"


class InMemoryDB:
    def __init__(self, connected: bool = True) -> None:
        self.connected = connected

    async def connect(self) -> None:
        return None

    async def dispose(self) -> None:
        return None

    async def check_health(self) -> dict[str, Any]:
        return {"connected": self.connected, "error": None if self.connected else "PoolUnavailable"}

    @asynccontextmanager
    async def connection(self, tenant_id: UUID | None = None) -> AsyncIterator[object]:
        yield object()

    @asynccontextmanager
    async def transaction(self, tenant_id: UUID | None = None) -> AsyncIterator[object]:
        yield object()


class InMemoryAuditRepo:
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    async def insert_log(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        row = {
            "id": uuid4(),
            "tenant_id": kwargs["tenant_id"],
            "actor_type": kwargs["actor_type"],
            "actor_id": kwargs["actor_id"],
            "delegated_by_user_id": kwargs.get("delegated_by_user_id"),
            "action": kwargs["action"],
            "resource_type": kwargs["resource_type"],
            "resource_id": kwargs.get("resource_id"),
            "decision": kwargs["decision"],
            "correlation_id": kwargs.get("correlation_id"),
            "context_json": kwargs.get("context_json") or {},
            "created_at": datetime.now(timezone.utc),
        }
        self.rows.append(row)
        return row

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
        filtered = [r for r in self.rows if r["tenant_id"] == tenant_id]
        if resource_id is not None:
            filtered = [r for r in filtered if r["resource_id"] == resource_id]
        if actor_id is not None:
            filtered = [r for r in filtered if r["actor_id"] == actor_id]
        if action is not None:
            filtered = [r for r in filtered if r["action"] == action]
        filtered = list(reversed(filtered))
        return filtered[offset : offset + limit], len(filtered)


class InMemoryEntityRepo:
    def __init__(self) -> None:
        self.rows: dict[UUID, dict[str, Any]] = {}

    async def create(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        row = {
            "id": uuid4(),
            "tenant_id": kwargs["tenant_id"],
            "entity_type": kwargs["entity_type"],
            "canonical_name": kwargs["canonical_name"],
            "risk_level": kwargs["risk_level"],
            "status": "active",
            "classification_level": kwargs["classification_level"],
            "acl_tags": list(kwargs["acl_tags"]),
            "attributes": dict(kwargs["attributes"]),
            "version": 1,
            "created_at": now,
            "updated_at": now,
            "deleted_at": None,
        }
        self.rows[row["id"]] = row
        return row

    async def get_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
        include_deleted: bool = False,
    ) -> dict[str, Any] | None:
        row = self.rows.get(entity_id)
        if row is None or row["tenant_id"] != tenant_id:
            return None
        if not include_deleted and row["deleted_at"] is not None:
            return None
        return row

    async def list_entities(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_type: str | None = None,
        risk_level: int | None = None,
        status: str | None = None,
        attributes_filter: dict[str, Any] | None = None,
        include_deleted: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        filtered = [r for r in self.rows.values() if r["tenant_id"] == tenant_id]
        if not include_deleted:
            filtered = [r for r in filtered if r["deleted_at"] is None]
        if entity_type is not None:
            filtered = [r for r in filtered if r["entity_type"] == entity_type]
        if risk_level is not None:
            filtered = [r for r in filtered if r["risk_level"] == risk_level]
        if status is not None:
            filtered = [r for r in filtered if r["status"] == status]
        if attributes_filter:
            filtered = [
                r
                for r in filtered
                if all(r["attributes"].get(k) == v for k, v in attributes_filter.items())
            ]
        return filtered[offset : offset + limit], len(filtered)

    async def update(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        row = await self.get_by_id(conn, tenant_id=tenant_id, entity_id=entity_id)
        if row is None:
            return None
        row.update(updates)
        row["version"] += 1
        row["updated_at"] = datetime.now(timezone.utc)
        return row

    async def soft_delete(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        entity_id: UUID,
    ) -> dict[str, Any] | None:
        row = await self.get_by_id(conn, tenant_id=tenant_id, entity_id=entity_id)
        if row is None:
            return None
        now = datetime.now(timezone.utc)
        row["status"] = "archived"
        row["deleted_at"] = now
        row["updated_at"] = now
        row["version"] += 1
        return row


class InMemoryRelationshipRepo:
    def __init__(self, entity_repo: InMemoryEntityRepo) -> None:
        self.entity_repo = entity_repo
        self.rows: dict[UUID, dict[str, Any]] = {}

    async def entities_exist_for_tenant(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        source_entity_id: UUID,
        target_entity_id: UUID,
    ) -> bool:
        src = await self.entity_repo.get_by_id(conn, tenant_id=tenant_id, entity_id=source_entity_id)
        dst = await self.entity_repo.get_by_id(conn, tenant_id=tenant_id, entity_id=target_entity_id)
        return src is not None and dst is not None

    async def create(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        row = {
            "id": uuid4(),
            **kwargs,
            "created_at": now,
            "updated_at": now,
            "deleted_at": None,
        }
        self.rows[row["id"]] = row
        return row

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
        filtered = [
            r for r in self.rows.values() if r["tenant_id"] == tenant_id and r["deleted_at"] is None
        ]
        if source_entity_id is not None:
            filtered = [r for r in filtered if r["source_entity_id"] == source_entity_id]
        if target_entity_id is not None:
            filtered = [r for r in filtered if r["target_entity_id"] == target_entity_id]
        if relation_type is not None:
            filtered = [r for r in filtered if r["relation_type"] == relation_type]
        if risk_level is not None:
            filtered = [r for r in filtered if r["risk_level"] == risk_level]
        return filtered[offset : offset + limit], len(filtered)

    async def soft_delete(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        relationship_id: UUID,
    ) -> dict[str, Any] | None:
        row = self.rows.get(relationship_id)
        if row is None or row["tenant_id"] != tenant_id or row["deleted_at"] is not None:
            return None
        now = datetime.now(timezone.utc)
        row["deleted_at"] = now
        row["updated_at"] = now
        return row


class InMemoryCaseRepo:
    def __init__(self) -> None:
        self.rows: dict[UUID, dict[str, Any]] = {}
        self.links: dict[tuple[UUID, UUID], dict[str, Any]] = {}

    async def create(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        for existing in self.rows.values():
            if existing["tenant_id"] == kwargs["tenant_id"] and existing["case_code"] == kwargs["case_code"]:
                raise FakeUniqueError("duplicate case_code")
        now = datetime.now(timezone.utc)
        row = {
            "id": uuid4(),
            **kwargs,
            "status": "open",
            "created_at": now,
            "updated_at": now,
            "deleted_at": None,
        }
        self.rows[row["id"]] = row
        return row

    async def get_by_id(self, conn: Any, *, tenant_id: UUID, case_id: UUID) -> dict[str, Any] | None:
        row = self.rows.get(case_id)
        if row is None or row["tenant_id"] != tenant_id or row["deleted_at"] is not None:
            return None
        return row

    async def list_cases(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        status: str | None = None,
        priority: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        filtered = [
            r for r in self.rows.values() if r["tenant_id"] == tenant_id and r["deleted_at"] is None
        ]
        if status is not None:
            filtered = [r for r in filtered if r["status"] == status]
        if priority is not None:
            filtered = [r for r in filtered if r["priority"] == priority]
        return filtered[offset : offset + limit], len(filtered)

    async def update(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        row = await self.get_by_id(conn, tenant_id=tenant_id, case_id=case_id)
        if row is None:
            return None
        row.update(updates)
        row["updated_at"] = datetime.now(timezone.utc)
        return row

    async def link_entity(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        entity_id: UUID,
        role_in_case: str,
    ) -> dict[str, Any]:
        row = {
            "tenant_id": tenant_id,
            "case_id": case_id,
            "entity_id": entity_id,
            "role_in_case": role_in_case,
            "added_at": datetime.now(timezone.utc),
        }
        self.links[(case_id, entity_id)] = row
        return row

    async def unlink_entity(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        case_id: UUID,
        entity_id: UUID,
    ) -> bool:
        row = self.links.get((case_id, entity_id))
        if row is None or row["tenant_id"] != tenant_id:
            return False
        del self.links[(case_id, entity_id)]
        return True


class InMemoryDocumentRepo:
    def __init__(self) -> None:
        self.rows: dict[UUID, dict[str, Any]] = {}

    async def create(self, conn: Any, **kwargs: Any) -> dict[str, Any]:
        digest = kwargs.get("sha256_hash") or hashlib.sha256(kwargs["content"].encode("utf-8")).hexdigest()
        for existing in self.rows.values():
            if existing["tenant_id"] == kwargs["tenant_id"] and existing["sha256_hash"] == digest:
                raise FakeUniqueError("duplicate sha256_hash")
        now = datetime.now(timezone.utc)
        row = {
            "id": uuid4(),
            "tenant_id": kwargs["tenant_id"],
            "title": kwargs["title"],
            "source_uri": kwargs.get("source_uri"),
            "sha256_hash": digest,
            "language": kwargs["language"],
            "content": kwargs["content"],
            "metadata": dict(kwargs["metadata"]),
            "classification_level": kwargs["classification_level"],
            "acl_tags": list(kwargs["acl_tags"]),
            "created_at": now,
            "updated_at": now,
            "deleted_at": None,
        }
        self.rows[row["id"]] = row
        return row

    async def get_by_id(self, conn: Any, *, tenant_id: UUID, document_id: UUID) -> dict[str, Any] | None:
        row = self.rows.get(document_id)
        if row is None or row["tenant_id"] != tenant_id or row["deleted_at"] is not None:
            return None
        return row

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
        filtered = [
            r for r in self.rows.values() if r["tenant_id"] == tenant_id and r["deleted_at"] is None
        ]
        if language is not None:
            filtered = [r for r in filtered if r["language"] == language]
        if classification_level is not None:
            filtered = [r for r in filtered if r["classification_level"] <= classification_level]
        if search_query:
            term = search_query.lower()
            filtered = [
                r for r in filtered if term in r["title"].lower() or term in r["content"].lower()
            ]
        return filtered[offset : offset + limit], len(filtered)


def build_test_client(connected: bool = True) -> TestClient:
    entity_repo = InMemoryEntityRepo()
    app = create_app(
        settings=Settings(),
        database=InMemoryDB(connected=connected),
        entity_repo=entity_repo,
        relationship_repo=InMemoryRelationshipRepo(entity_repo),
        case_repo=InMemoryCaseRepo(),
        document_repo=InMemoryDocumentRepo(),
        audit_repo=InMemoryAuditRepo(),
    )
    return TestClient(app)


def auth_headers(tenant_id: UUID, actor_id: str = "analyst_kyc", role: str = "analyst") -> dict[str, str]:
    return {
        "X-Tenant-Id": str(tenant_id),
        "X-Actor-Id": actor_id,
        "X-Actor-Role": role,
    }


def test_entities_crud_tenant_isolation_and_audit() -> None:
    client = build_test_client()
    tenant_a = uuid4()
    tenant_b = uuid4()

    create_resp = client.post(
        "/api/v1/entities",
        headers=auth_headers(tenant_a),
        json={
            "entity_type": "supplier",
            "canonical_name": "Iberia Supply Chain SL",
            "risk_level": 3,
            "attributes": {"country": "ES", "risk": "high"},
        },
    )
    assert create_resp.status_code == 201
    entity_id = create_resp.json()["id"]

    list_resp = client.get(
        "/api/v1/entities",
        headers=auth_headers(tenant_a),
        params={"attributes_filter": json.dumps({"risk": "high"}), "risk_level": 3},
    )
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] == 1

    cross_tenant = client.get(f"/api/v1/entities/{entity_id}", headers=auth_headers(tenant_b))
    assert cross_tenant.status_code == 404

    patch_resp = client.patch(
        f"/api/v1/entities/{entity_id}",
        headers=auth_headers(tenant_a),
        json={"risk_level": 2},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["version"] == 2

    delete_resp = client.delete(f"/api/v1/entities/{entity_id}", headers=auth_headers(tenant_a))
    assert delete_resp.status_code == 200
    assert delete_resp.json()["status"] == "archived"

    audit_resp = client.get(
        "/api/v1/audit-logs",
        headers=auth_headers(tenant_a),
        params={"entity_id": entity_id},
    )
    assert audit_resp.status_code == 200
    actions = [item["action"] for item in audit_resp.json()["items"]]
    assert actions == ["entity.soft_delete", "entity.update", "entity.create"]

    audit_other_tenant = client.get(
        "/api/v1/audit-logs",
        headers=auth_headers(tenant_b),
        params={"entity_id": entity_id},
    )
    assert audit_other_tenant.status_code == 200
    assert audit_other_tenant.json()["total"] == 0


def test_relationships_self_loop_window_and_cross_tenant_guards() -> None:
    client = build_test_client()
    tenant_a = uuid4()
    tenant_b = uuid4()

    e1 = client.post(
        "/api/v1/entities",
        headers=auth_headers(tenant_a),
        json={"entity_type": "beneficial_owner", "canonical_name": "Ana Ruiz"},
    ).json()["id"]
    e2 = client.post(
        "/api/v1/entities",
        headers=auth_headers(tenant_a),
        json={"entity_type": "supplier", "canonical_name": "Delta Maritime"},
    ).json()["id"]
    e_other = client.post(
        "/api/v1/entities",
        headers=auth_headers(tenant_b),
        json={"entity_type": "supplier", "canonical_name": "External Corp"},
    ).json()["id"]

    self_loop = client.post(
        "/api/v1/relationships",
        headers=auth_headers(tenant_a),
        json={"source_entity_id": e1, "target_entity_id": e1, "relation_type": "OWNS"},
    )
    assert self_loop.status_code == 422

    now = datetime.now(timezone.utc)
    bad_window = client.post(
        "/api/v1/relationships",
        headers=auth_headers(tenant_a),
        json={
            "source_entity_id": e1,
            "target_entity_id": e2,
            "relation_type": "OWNS",
            "valid_from": now.isoformat(),
            "valid_to": (now - timedelta(days=5)).isoformat(),
        },
    )
    assert bad_window.status_code == 422

    cross_tenant_rel = client.post(
        "/api/v1/relationships",
        headers=auth_headers(tenant_a),
        json={"source_entity_id": e1, "target_entity_id": e_other, "relation_type": "OWNS"},
    )
    assert cross_tenant_rel.status_code == 404

    ok_rel = client.post(
        "/api/v1/relationships",
        headers=auth_headers(tenant_a),
        json={
            "source_entity_id": e1,
            "target_entity_id": e2,
            "relation_type": "OWNS",
            "weight": str(Decimal("0.600")),
            "risk_level": 2,
        },
    )
    assert ok_rel.status_code == 201
    rel_id = ok_rel.json()["id"]

    listed = client.get(
        "/api/v1/relationships",
        headers=auth_headers(tenant_a),
        params={"source_entity_id": e1, "relation_type": "OWNS"},
    )
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    revoked = client.delete(f"/api/v1/relationships/{rel_id}", headers=auth_headers(tenant_a))
    assert revoked.status_code == 200


def test_cases_documents_rbac_and_health_db() -> None:
    client = build_test_client(connected=True)
    tenant_a = uuid4()

    assert client.get("/health/db").status_code == 200

    forbidden = client.post(
        "/api/v1/cases",
        headers=auth_headers(tenant_a, role="auditor_viewer"),
        json={"case_code": "KYC-001", "title": "Caso Auditoria"},
    )
    assert forbidden.status_code == 403

    bad_tenant = client.get("/api/v1/cases", headers={"X-Tenant-Id": "not-a-uuid"})
    assert bad_tenant.status_code == 400

    entity_id = client.post(
        "/api/v1/entities",
        headers=auth_headers(tenant_a),
        json={"entity_type": "organization", "canonical_name": "Nordic Trading"},
    ).json()["id"]

    case_resp = client.post(
        "/api/v1/cases",
        headers=auth_headers(tenant_a),
        json={"case_code": "KYC-2026-100", "title": "Debida Diligencia Nordic"},
    )
    assert case_resp.status_code == 201
    case_id = case_resp.json()["id"]

    dup_case = client.post(
        "/api/v1/cases",
        headers=auth_headers(tenant_a),
        json={"case_code": "KYC-2026-100", "title": "Duplicado"},
    )
    assert dup_case.status_code == 409

    link_resp = client.post(
        f"/api/v1/cases/{case_id}/entities",
        headers=auth_headers(tenant_a),
        json={"entity_id": entity_id, "role_in_case": "primary_supplier"},
    )
    assert link_resp.status_code == 201

    unlink_resp = client.delete(
        f"/api/v1/cases/{case_id}/entities/{entity_id}",
        headers=auth_headers(tenant_a),
    )
    assert unlink_resp.status_code == 200

    doc_resp = client.post(
        "/api/v1/documents",
        headers=auth_headers(tenant_a),
        json={
            "title": "Acta Societaria 2026",
            "language": "spanish",
            "content": "Participacion societaria del proveedor en jurisdiccion de riesgo.",
        },
    )
    assert doc_resp.status_code == 201
    doc_id = doc_resp.json()["id"]

    dup_doc = client.post(
        "/api/v1/documents",
        headers=auth_headers(tenant_a),
        json={
            "title": "Acta Duplicada",
            "language": "spanish",
            "content": "Participacion societaria del proveedor en jurisdiccion de riesgo.",
        },
    )
    assert dup_doc.status_code == 409

    get_doc = client.get(f"/api/v1/documents/{doc_id}", headers=auth_headers(tenant_a))
    assert get_doc.status_code == 200

    offline_client = build_test_client(connected=False)
    assert offline_client.get("/health/db").status_code == 503
