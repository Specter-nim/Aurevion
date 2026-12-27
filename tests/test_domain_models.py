from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.domain.models import (
    ActorType,
    AgentDraft,
    AuditDecision,
    AuditLog,
    Document,
    DocumentEmbedding,
    DocumentLanguage,
    DraftStatus,
    DraftType,
    Entity,
    EntityRelationship,
    EntityType,
    InvestigationCase,
    Tenant,
)


def test_kyc_entity_and_relationship_validation() -> None:
    tenant = Tenant(slug="acme-kyc", name="ACME Compliance")
    supplier = Entity(
        tenant_id=tenant.id,
        entity_type=EntityType.SUPPLIER,
        canonical_name="Global Logistics SA",
        risk_level=2,
        attributes={"country": "ES", "tax_id": "B12345678"},
    )
    owner = Entity(
        tenant_id=tenant.id,
        entity_type=EntityType.BENEFICIAL_OWNER,
        canonical_name="Maria Lopez",
        risk_level=1,
    )
    rel = EntityRelationship(
        tenant_id=tenant.id,
        source_entity_id=owner.id,
        target_entity_id=supplier.id,
        relation_type="OWNS",
        weight=Decimal("0.750"),
        risk_level=2,
    )
    assert rel.tenant_id == tenant.id
    assert rel.source_entity_id == owner.id


def test_relationship_rejects_self_loop_and_invalid_window() -> None:
    tenant_id = uuid4()
    entity_id = uuid4()
    with pytest.raises(ValidationError):
        EntityRelationship(
            tenant_id=tenant_id,
            source_entity_id=entity_id,
            target_entity_id=entity_id,
            relation_type="OWNS",
        )

    now = datetime.now(timezone.utc)
    with pytest.raises(ValidationError):
        EntityRelationship(
            tenant_id=tenant_id,
            source_entity_id=uuid4(),
            target_entity_id=uuid4(),
            relation_type="SUPPLIES",
            valid_from=now,
            valid_to=now - timedelta(days=1),
        )


def test_document_embedding_requires_768_dimensions() -> None:
    tenant_id = uuid4()
    doc = Document(
        tenant_id=tenant_id,
        title="Informe KYC Proveedor",
        sha256_hash="a" * 64,
        language=DocumentLanguage.SPANISH,
        content="Evaluacion de debida diligencia del proveedor.",
    )
    valid_emb = DocumentEmbedding(
        tenant_id=tenant_id,
        document_id=doc.id,
        chunk_index=0,
        chunk_text=doc.content,
        model_name="nomic-embed-text",
        model_version="v1.5",
        embedding=[0.01] * 768,
    )
    assert len(valid_emb.embedding) == 768

    with pytest.raises(ValidationError):
        DocumentEmbedding(
            tenant_id=tenant_id,
            document_id=doc.id,
            chunk_index=1,
            chunk_text=doc.content,
            embedding=[0.01] * 128,
        )


def test_agent_draft_hitl_requires_evidence_and_audit_log() -> None:
    tenant_id = uuid4()
    case = InvestigationCase(
        tenant_id=tenant_id,
        case_code="KYC-2026-001",
        title="Revision Proveedor Tier-1",
        created_by="analyst_1",
    )
    draft = AgentDraft(
        tenant_id=tenant_id,
        case_id=case.id,
        draft_type=DraftType.RELATIONSHIP,
        payload={"relation_type": "OWNS"},
        evidence_ids=[uuid4()],
        requested_by="analyst_1",
    )
    assert draft.status == DraftStatus.PENDING_APPROVAL

    with pytest.raises(ValidationError):
        AgentDraft(
            tenant_id=tenant_id,
            draft_type=DraftType.CASE_NOTE,
            payload={"note": "Sin evidencia"},
            evidence_ids=[],
            requested_by="analyst_1",
        )

    audit = AuditLog(
        tenant_id=tenant_id,
        actor_type=ActorType.AI_AGENT,
        actor_id="kyc_assistant",
        delegated_by_user_id="analyst_1",
        action="create_draft_proposal",
        resource_type="agent_draft",
        resource_id=str(draft.id),
        decision=AuditDecision.ALLOW,
    )
    assert audit.delegated_by_user_id == "analyst_1"
