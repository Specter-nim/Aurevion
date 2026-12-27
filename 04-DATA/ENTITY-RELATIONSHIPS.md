# AUREVION — Diseño Lógico Relacional y Grafos en PostgreSQL 17

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 3 superado el 27/12/2026 — alineado con migración Fase 1 en `migrations/`)  
**Documentos relacionados:** [`DOMAIN-MODEL.md`](./DOMAIN-MODEL.md) | [`POSTGRESQL-RESULTS.md`](../02-BENCHMARKS/POSTGRESQL-RESULTS.md) | [`DATA-ARCHITECTURE.md`](../03-ARCHITECTURE/DATA-ARCHITECTURE.md)

---

## 1. Organización de Esquemas en PostgreSQL 17

Para mantener separación lógica limpia dentro del monolito modular (`ADR-006`) y facilitar control de privilegios en base de datos:

| Esquema | Propósito | Tablas Principales (Fase 1 MVP) |
| :--- | :--- | :--- |
| **`core`** | Tenencia, ontología principal y casos | `tenants`, `entities`, `entity_relationships`, `cases`, `case_entities` |
| **`docs`** | Ingestión, documentos y embeddings versionados | `documents`, `document_embeddings` (`vector(768)` versionado por modelo) |
| **`ai`** | Borradores HITL y trazas de agentes | `agent_drafts` (evolucionable con `agent_runs`/`agent_steps` en Fase 3) |
| **`audit`** | Bitácora inmutable (`append-only`) | `audit_logs` *(rol de aplicación sin `UPDATE`/`DELETE`)* |

---

## 2. Definición Lógica de Tablas Clave

### 2.1 `core.tenants` y `core.entities`
- **Tenencia (`ADR-015`):** `core.tenants` registra la organización activa (operación monotenant en MVP con `tenant_id UUID NOT NULL` obligatorio en todas las tablas del dominio, preparado para Row-Level Security en V2).
- **Claves de `entities`:** `id UUID PRIMARY KEY`, `tenant_id UUID NOT NULL REFERENCES core.tenants(id)`, `entity_type VARCHAR(64) NOT NULL` (ej. `organization`, `person`, `supplier`, `contract`, `beneficial_owner`, `location`).
- **Atributos núcleo:** `canonical_name TEXT NOT NULL`, `risk_level SMALLINT` (`0..3`), `status VARCHAR(20)` (`active`, `archived`, `merged`), `classification_level SMALLINT NOT NULL`, `acl_tags TEXT[]`.
- **Atributos dinámicos:** `attributes JSONB NOT NULL DEFAULT '{}'::jsonb`.
- **Control temporal y borrado lógico:** `version INT NOT NULL DEFAULT 1`, `created_at TIMESTAMPTZ`, `updated_at TIMESTAMPTZ`, `deleted_at TIMESTAMPTZ NULL`.

### 2.2 `core.entity_relationships`
- **Claves:** `id UUID PRIMARY KEY`, `tenant_id UUID NOT NULL REFERENCES core.tenants(id)`, `source_entity_id UUID NOT NULL`, `target_entity_id UUID NOT NULL`, `relation_type VARCHAR(64) NOT NULL`.
- **Semántica y riesgo:** `weight NUMERIC(4,3)` (`0.000..1.000`), `confidence NUMERIC(4,3)`, `risk_level SMALLINT`, `valid_from TIMESTAMPTZ`, `valid_to TIMESTAMPTZ`, `attributes JSONB`, `evidence_document_id UUID NULL`.
- **Seguridad y ciclo de vida:** `classification_level SMALLINT NOT NULL`, `acl_tags TEXT[]`, `deleted_at TIMESTAMPTZ NULL`.
- **Restricción:** `CHECK (source_entity_id <> target_entity_id)` salvo relación reflexiva explícitamente autorizada por tipo.

### 2.3 `docs.documents` y `docs.document_embeddings`
- **`docs.documents`:** `id UUID PRIMARY KEY`, `tenant_id UUID NOT NULL`, `title TEXT NOT NULL`, `source_uri TEXT`, `sha256_hash CHAR(64) NOT NULL`, `language VARCHAR(16)` (`spanish` | `english`), `content TEXT NOT NULL`, `metadata JSONB`, `fts_es TSVECTOR`, `fts_en TSVECTOR`, `classification_level SMALLINT NOT NULL`, `acl_tags TEXT[]`, `deleted_at TIMESTAMPTZ NULL`.
- **`docs.document_embeddings` (`ADR-010`):** `id UUID PRIMARY KEY`, `tenant_id UUID NOT NULL`, `document_id UUID NOT NULL REFERENCES docs.documents(id)`, `chunk_index INT NOT NULL`, `chunk_text TEXT NOT NULL`, `model_name VARCHAR(128) NOT NULL` (`nomic-embed-text` o `multilingual-e5-base`), `model_version VARCHAR(64) NOT NULL`, `embedding VECTOR(768) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`.

### 2.4 `core.cases`, `ai.agent_drafts` y `audit.audit_logs`
- **`core.cases`:** Casos de investigación KYC/Compliance con estado (`open`, `in_review`, `closed`), prioridad, `classification_level` y `tenant_id`.
- **`ai.agent_drafts` (`ADR-016`):** Borradores propuestos por agentes (`draft_type`, `payload JSONB`, `evidence_ids UUID[]`, `status` = `pending_approval` | `approved` | `rejected`, `requested_by`, `reviewed_by`).
- **`audit.audit_logs` (`RNF-014`):** Bitácora `append-only` inmutable con `actor_type`, `actor_id`, `delegated_by_user_id`, `action`, `resource_type`, `resource_id`, `decision` y `context_json`.

---

## 3. Estrategia de Indexación Basada en Benchmarks

| Tabla | Índice Propuesto | Tipo | Evidencia Local (`02-BENCHMARKS/`) |
| :--- | :--- | :--- | :--- |
| `core.entities` | `(tenant_id, entity_type, risk_level) WHERE deleted_at IS NULL` | B-tree parcial | Filtros estructurados rápidos |
| `core.entities` | `USING gin (attributes jsonb_path_ops)` | GIN | `BENCH-005C1`: `1.513 ms` → `~0.077 ms` en 1 % selectividad |
| `core.entity_relationships` | `(tenant_id, source_entity_id, relation_type, risk_level) INCLUDE (target_entity_id, classification_level) WHERE deleted_at IS NULL` | B-tree covering | `BENCH-006A`: `0.993 ms` media / `1.391 ms` P95 (4 saltos) y `0.075 ms` filtrado |
| `core.entity_relationships` | `(tenant_id, target_entity_id, relation_type) WHERE deleted_at IS NULL` | B-tree | Habilita recorridos inversos/bidireccionales |
| `docs.documents` | `USING gin (fts_es)` y `USING gin (fts_en)` | GIN | `BENCH-006A`: `0.380 ms` (ES) / `0.501 ms` P95 (EN) en `20k` docs (`1.37 MB` índice) |
| `docs.document_embeddings` | `USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)` | HNSW (`pgvector`) | `BENCH-005C4-E`: `0.418 ms` media / `0.647 ms` P95 / `100 %` recall (`768` dim.) |

---

## 4. Patrón de Consultas de Grafo Seguro (`WITH RECURSIVE ... CYCLE`)

Basado directamente en el éxito de `BENCH-006A`, los recorridos multi-salto deben cumplir **cuatro salvaguardas obligatorias**:

1. **Prevención nativa de ciclos:** Uso obligatorio de la cláusula `CYCLE target_entity_id SET is_cycle USING path` de PostgreSQL 17, deteniendo cualquier rama donde `is_cycle = true`.
2. **Límite estricto de profundidad:** `depth < :max_depth` (valor por defecto `3`, máximo MVP `4` saltos).
3. **Control de explosión combinatoria (*fan-out cap*):**
   - Aplicar `LIMIT` de expansión por salto (ej. máximo `200` aristas por nivel ordenadas por `risk_level DESC, weight DESC`) y límite global de nodos devueltos (ej. `500` nodos por consulta UI).
   - Aplicar `SET LOCAL statement_timeout = '5s'` en consultas interactivas de grafo para proteger el presupuesto de CPU.
4. **Poda de permisos ABAC dentro del CTE recursivo:**
   - El predicado de seguridad (`r.tenant_id = :tenant AND r.classification_level <= :user_clearance AND e.classification_level <= :user_clearance AND r.deleted_at IS NULL`) se evalúa **en cada salto de la parte recursiva**, nunca solo al final.
   - Si se activa Row-Level Security (RLS) en PostgreSQL (`Q-10`), las políticas RLS refuerzan esta poda a nivel de motor de base de datos, impidiendo inferir la existencia de nodos intermedios restringidos.
