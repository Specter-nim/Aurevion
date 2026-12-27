# AUREVION — Hoja de Ruta por Fases de Implementación (Implementation Phases)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026 — Fase 1 en arranque)  
**Documentos relacionados:** [`MILESTONES.md`](./MILESTONES.md) | [`ACCEPTANCE-CRITERIA.md`](./ACCEPTANCE-CRITERIA.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

> **Estado de compuertas:** La Fase 0 (Gates 1–4) fue **aprobada el 27/12/2026** tras el cierre de `Q-01` a `Q-14`, habilitando el arranque controlado de la Fase 1.

---

## 1. Vista General de Fases Incrementales

```mermaid
flowchart LR
    F0["Fase 0\nCierre de Arquitectura\n(Gates 1-4)"] --> F1["Fase 1\nCore de Datos,\nSeguridad y Ontología"]
    F1 --> F2["Fase 2\nIngestión, Búsqueda\nHíbrida y Grafos"]
    F2 --> F3["Fase 3\nAgentes de IA\nAuditables (HITL)"]
    F3 --> F4["Fase 4\nUI Analítica y\nPreparación Híbrida"]
```

---

## 2. Detalle por Fase

### Fase 0 — Cierre de Arquitectura y Gobernanza *(COMPLETADA el 27/12/2026)*
- **Objetivo:** Resolver las 14 preguntas de [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md), congelar los ADRs en [`DECISION-LOG.md`](../00-FOUNDATION/DECISION-LOG.md) y aprobar los Gates 1–4.
- **Entregables cerrados:** Documentación aprobada sin bloqueos pendientes, vertical piloto KYC/Compliance (`ADR-013`), stack FastAPI + React/Next.js con `pnpm` (`ADR-009`), umbral `Recall@10` ≥ 95 %/90 % y embeddings `768` dim. versionados (`ADR-010`), estrategia IA local-first (`ADR-011`) y presupuesto WSL2 `4 CPUs / 6 GB` + PG dev `1.0 CPU / 1.5 GiB` (`ADR-007`).
- **Validaciones opcionales previas:** Ejecutar `BENCH-008` (solo si se elige inferencia local RTX 5070) y `BENCH-009` (prueba de restauración).

### Fase 1 — Core de Datos, Seguridad Base y Ontología *(EN CURSO)*
- **Objetivo:** Establecer la base reproducible del monolito modular (`FastAPI`), esquema SQL versionado en PostgreSQL 17 (`tenants`, `entities`, `entity_relationships`, `documents`, `document_embeddings`, `cases`, `audit_logs`, `agent_drafts`), configuración aislada `docker-compose.dev.yml`, autenticación/RBAC/ABAC y modelos de dominio KYC/Compliance.
- **Requisitos cubiertos:** `RF-006` a `RF-010`, `RF-023`, `RF-024`, `RNF-007` a `RNF-015`.
- **Salida verificable:** API autenticada funcionando en `127.0.0.1`, bitácora `append-only` verificada y prueba de respaldo/restauración (`BENCH-009`) superada.

### Fase 2 — Pipeline de Ingestión, Búsqueda Híbrida y Grafos
- **Objetivo:** Implementar carga de archivos (`CSV`, `JSON`, `PDF`, `TXT`) con deduplicación SHA-256, chunking, indexación FTS bilingüe ES/EN, generación de embeddings (`768` dim.) en `pgvector` HNSW, motor de búsqueda híbrida RRF y recorridos de grafo con `WITH RECURSIVE ... CYCLE` + poda ABAC + *fan-out cap*.
- **Requisitos cubiertos:** `RF-001` a `RF-004`, `RF-012` a `RF-018`, `RNF-001` a `RNF-006`.
- **Salida verificable:** Superación del benchmark integrado **`BENCH-010`** (escala media, RRF + filtros ABAC + recall real ≥ umbral aprobado `Q-04` + cero violaciones de cuota 70 %/75 %).

### Fase 3 — Agentes de IA Controlados y Auditables
- **Objetivo:** Construir el orquestador de agentes con adaptadores desacoplados (`LLMProvider`, `EmbeddingProvider`), lista blanca de herramientas de solo lectura/borrador, *guardrails* anti-*prompt injection*, verificación determinista de citas, flujo de aprobación humana (*HITL*) y *circuit breaker* de presupuesto/tokens.
- **Requisitos cubiertos:** `RF-019` a `RF-022`, `RF-023` (trazas IA), `RNF-011`, `RNF-018`.
- **Salida verificable:** Batería de pruebas adversarias de inyección indirecta aprobada, 100 % de citas verificadas y trazabilidad completa en `ai.agent_runs`/`ai.agent_steps`.

### Fase 4 — Interfaz Analítica Web y Preparación para Despliegue Híbrido
- **Objetivo:** Entregar la interfaz web analítica (búsqueda híbrida unificada, fichas de entidad con evidencias, explorador de grafos 2D, gestión de casos, bandeja de aprobación de propuestas IA y vista de auditoría) y validar el empaquetado portátil hacia entorno híbrido (`Nivel 1` / `Nivel 2`).
- **Requisitos cubiertos:** `RF-025`, `RNF-016`, `RNF-017`.
- **Salida verificable:** Piloto extremo a extremo del caso de uso seleccionado (`Q-01`) en local y paquete de despliegue reproducible validado.
