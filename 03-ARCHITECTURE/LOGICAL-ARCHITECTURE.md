> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura Lógica (Logical Architecture)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`SYSTEM-OVERVIEW.md`](./SYSTEM-OVERVIEW.md) | [`DATA-ARCHITECTURE.md`](./DATA-ARCHITECTURE.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Estilo Arquitectónico: Monolito Modular (`ADR-006`)

Se propone construir el backend de AUREVION como un **monolito modular** organizado por dominios de negocio con fronteras estrictas (cada módulo expone únicamente servicios/interfaces públicas y es propietario de sus tablas dentro de su esquema PostgreSQL).

**Justificación técnica:**
- En el entorno local actual (WSL2 limitado a `2 CPUs` / `~4.1 GB RAM`, o `4 CPUs` / `6–8 GB` si se aprueba `Q-09`), dividir en microservicios multiplicaría el consumo base de RAM y latencia sin aportar beneficio funcional en el MVP.
- Mantener contratos internos limpios y esquemas separados (`core`, `docs`, `sec`, `ai`, `audit`) permite extraer el **Worker de Ingestión** o el **Servicio de Agentes IA** a procesos independientes en V2 sin reescribir la lógica de negocio.

> **Stack tecnológico aprobado (`ADR-009` / `ADR-019`):** Backend en **Python 3.13 + FastAPI** (licencias permisivas `MIT` / `Apache 2.0` / `BSD`, evitando dependencias GPL estrictas) y Frontend en **TypeScript (React / Next.js con `pnpm`)**.

---

## 2. Diagrama de Componentes Lógicos (C4 — Nivel 2/3)

```mermaid
flowchart TB
    UI["Frontend Web Analítico\n(Búsqueda, Ficha Entidad, Grafo 2D, Casos, Chat Agente)"]

    subgraph BE["Backend AUREVION — Monolito Modular (API REST/JSON)"]
        GW["Capa API + AuthN/AuthZ (RBAC/ABAC) + Rate Limit"]

        subgraph MODS["Módulos de Dominio"]
            M_ING["Módulo Ingestión\nParsers, Chunking, Linaje"]
            M_ONT["Módulo Ontología y Casos\nEntidades, Enlaces, Eventos, Casos"]
            M_BUS["Módulo Búsqueda Híbrida\nFTS ES/EN + pgvector + RRF"]
            M_GRF["Módulo Grafos\nCTE CYCLE + Fan-out Cap + Rutas"]
            M_IA["Módulo Agentes IA\nOrquestador, Whitelist Tools, Guardrails"]
            M_AUD["Módulo Seguridad y Auditoría\nBitácora Append-Only, Políticas"]
        end

        ADAPT["Puertos / Adaptadores\nStorageAdapter | LLMProvider | EmbeddingProvider"]
    end

    WRK["Worker Asíncrono Ligero\n(Indexación, Embeddings por lotes)"]
    PG[("PostgreSQL 17 + pgvector\nEsquemas: core, docs, sec, ai, audit")]
    FS[("Almacén Binarios\nLocal D: / S3")]

    UI --> GW
    GW --> M_ING & M_ONT & M_BUS & M_GRF & M_IA & M_AUD
    M_IA --> M_BUS & M_GRF & M_ONT & ADAPT
    M_ING --> WRK --> ADAPT
    M_ING & M_ONT & M_BUS & M_GRF & M_IA & M_AUD --> PG
    ADAPT --> FS
```

---

## 3. Responsabilidades por Capa

| Capa | Responsabilidad | Regla de Dependencia |
| :--- | :--- | :--- |
| **Presentación (Frontend)** | Interfaz de búsqueda híbrida, fichas de entidades/evidencias, explorador de grafos 2D, gestión de casos, bandeja de propuestas IA y vista de auditoría. | Consume únicamente la API HTTPS/JSON versionada (`/api/v1/...`). |
| **Entrada y Seguridad (API)** | Validación estricta de esquemas de entrada, autenticación de sesión/token, resolución de contexto ABAC (`tenant_id`, `clearance`, `roles`), *correlation ID* y límites de tasa. | Inyecta el `SecurityContext` inmutable en toda llamada de dominio. |
| **Dominio (Módulos)** | Lógica de negocio pura por agregado; aplica reglas de integridad, *fan-out caps*, citas obligatorias y auditoría. | Sin acoplamiento directo a SDKs específicos de proveedores de IA o nube. |
| **Persistencia y Adaptadores** | Repositorios SQL parametrizados (cero SQL dinámico concatenado), adaptadores de almacenamiento binario y adaptadores de LLM/Embeddings. | Implementan interfaces definidas por el dominio. |

---

## 4. Contratos de API Principales (Borrador de Superficie)

Todos los endpoints bajo `/api/v1/` requieren autenticación, retornan respuestas estructuradas con `request_id` y respetan el contexto ABAC:

| Grupo | Operaciones Principales | Notas de Contrato |
| :--- | :--- | :--- |
| **`/auth` & `/admin`** | Login, perfil, gestión de roles y políticas | Acceso administrativo restringido a `system_admin`. |
| **`/ingest`** | `POST /ingest/files`, `GET /ingest/batches/{id}` | Devuelve `batch_id` y estado asíncrono de indexación. |
| **`/entities` & `/relations`** | CRUD tipado, búsqueda por alias, consulta de evidencias | Validación de `attributes` contra `entity_type`; `DELETE` ejecuta *soft delete*. |
| **`/search/hybrid`** | `POST /search/hybrid` (query, idioma, filtros, pesos RRF, `top_k`) | Devuelve fragmentos/entidades autorizados con score FTS, score vectorial y citas. |
| **`/graph/traverse`** | `POST /graph/traverse` (`root_id`, `max_depth <= 4`, filtros, `max_nodes`) | Garantiza terminación con `CYCLE` y poda ABAC por salto. |
| **`/cases`** | CRUD de casos, vinculación de ítems, exportación auditada | Control de membresía por caso (`case_members`). |
| **`/agents/runs`** | `POST /agents/runs`, `GET /agents/runs/{id}/trace`, `POST /agents/proposals/{id}/approve` | Ejecución asíncrona/streaming con trazas completas y aprobación HITL. |
| **`/audit/events`** | `GET /audit/events` (filtros por actor, recurso, fecha) | Solo lectura para `auditor_viewer` / `system_admin`. |
