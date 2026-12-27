# AUREVION — Matriz de Trazabilidad de Requisitos (Requirements Traceability Matrix)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 2 superado el 27/12/2026)  
**Propósito:** Conectar cada requisito funcional (`RF`) y no funcional (`RNF`) con la evidencia empírica de `02-BENCHMARKS/`, el componente de arquitectura propuesto en `03-ARCHITECTURE/` y `04-DATA/`, y su estado real de validación.

---

## Leyenda de Estado de Validación

- **`VALIDADO_LAB`**: Capacidad técnica base demostrada en benchmark local (no equivale a producción).
- **`PARCIAL_LAB`**: Base técnica probada, pero falta validar escala, filtros combinados o integración completa.
- **`PENDIENTE_VAL`**: Requiere benchmark dedicado (`BENCH-008`, `BENCH-009`, `BENCH-010`) o pruebas de integración/seguridad en implementación.
- **`DIFERIDO_F2`**: Decisión aprobada de diferir a Fase 2 (`ADR-018`) tras benchmark previo.

---

## 1. Trazabilidad de Requisitos Funcionales (`RF`)

| ID Requisito | Dominio | Evidencia de Benchmark (`02-BENCHMARKS/`) | Componente / Diseño Propuesto (`03-ARCHITECTURE/`, `04-DATA/`) | Estado de Validación |
| :--- | :--- | :--- | :--- | :--- |
| **RF-001 / RF-002** | Ingestión y linaje | `BENCH-005C1` (JSONB), `BENCH-006B` (escrituras `890 TPS`) | Módulo de Ingestión (`LOGICAL-ARCHITECTURE.md`) + `DATA-LIFECYCLE.md` | `PARCIAL_LAB` |
| **RF-003** | Chunking + FTS + Embeddings | `BENCH-005C3`, `BENCH-006A` (FTS), `BENCH-005C4-E` (`768` dim.) | Pipeline de Indexación + `SEARCH-STRATEGY.md` + `AI-ARCHITECTURE.md` | `PARCIAL_LAB` *(falta embedding real)* |
| **RF-004 / RF-005** | Mapeo configurable / Conectores | — | Módulo de Ingestión (adaptadores de fuentes) | `PENDIENTE_VAL` |
| **RF-006** | Entidades tipadas + JSONB | `BENCH-005C1` (`~0.077 ms` GIN), `BENCH-005C2 V2` (`10k` ent.) | Módulo Ontología + `DOMAIN-MODEL.md` + `ENTITY-RELATIONSHIPS.md` | `VALIDADO_LAB` |
| **RF-007 / RF-008** | Relaciones tipadas + Evidencias | `BENCH-005C2 V2`, `BENCH-006A` (`25k` aristas) | `DOMAIN-MODEL.md` + `ENTITY-RELATIONSHIPS.md` | `VALIDADO_LAB` |
| **RF-009 / RF-010** | Casos, versionado y *soft delete* | `BENCH-005B V2` / `006B` (transacciones PG17) | Módulo Casos + `DATA-LIFECYCLE.md` | `PARCIAL_LAB` |
| **RF-011** | Resolución de entidades (V2) | — | Tabla de alias en `ENTITY-RELATIONSHIPS.md` (motor en V2) | `PENDIENTE_VAL` |
| **RF-012** | FTS bilingüe ES/EN + ranking | `BENCH-005C3` (`0.028–0.134 ms`), `BENCH-006A` (`0.380–1.270 ms`, `20k` docs) | Módulo Búsqueda + `SEARCH-STRATEGY.md` | `VALIDADO_LAB` |
| **RF-013** | Búsqueda vectorial `pgvector` | `BENCH-005C4-D/E` (`0.418 ms` HNSW `768` dim., `100 %` recall) | Módulo Búsqueda + `DATA-ARCHITECTURE.md` + `SEARCH-STRATEGY.md` (`ADR-010`) | `VALIDADO_LAB` |
| **RF-014** | Búsqueda híbrida RRF + filtros | `BENCH-006A` + `BENCH-005C4-E` (evaluados por separado) | Motor Híbrido RRF en `SEARCH-STRATEGY.md` | `PARCIAL_LAB` *(pendiente `BENCH-010`)* |
| **RF-015** | Fuzzy search / Sinónimos | No probado todavía | Extensión `pg_trgm` / diccionarios PG (`SEARCH-STRATEGY.md`, `ADR-018`) | `DIFERIDO_F2` |
| **RF-016 / RF-017** | Grafos con ciclos + filtros + *fan-out cap* | `BENCH-006A` (`0.993 ms` / `1.391 ms` P95 en 4 saltos `CYCLE`; `0.075 ms` filtrado) | Módulo Grafos + `ENTITY-RELATIONSHIPS.md` | `VALIDADO_LAB` |
| **RF-018** | Caminos entre dos entidades | Basado en `BENCH-006A` (`WITH RECURSIVE ... CYCLE`) | Módulo Grafos (`LOGICAL-ARCHITECTURE.md`) | `PARCIAL_LAB` |
| **RF-019 / RF-020** | Agentes con herramientas + citas | `BENCH-007` (IA local pendiente `BENCH-008`) | Orquestador de Agentes (`AI-ARCHITECTURE.md`, `ADR-011`) | `PENDIENTE_VAL` |
| **RF-021** | Modo solo lectura / borrador HITL | — | Flujo de aprobación humana `agent_drafts` (`AI-ARCHITECTURE.md`, `ADR-016`) | `PENDIENTE_VAL` |
| **RF-022** | Adaptador desacoplado de IA | `BENCH-007` (`PyTorch+cpu`, `Ollama` ausente) | Puertos `LLMProvider` / `EmbeddingProvider` (`AI-ARCHITECTURE.md`) | `PENDIENTE_VAL` (`BENCH-008`) |
| **RF-023 / RF-024** | Auditoría inmutable + RBAC/ABAC | — | `SECURITY-ARCHITECTURE.md` + `OBSERVABILITY.md` + RLS/roles PG | `PENDIENTE_VAL` |
| **RF-025** | Exportación de casos | — | Módulo Casos + Auditoría (`LOGICAL-ARCHITECTURE.md`) | `PENDIENTE_VAL` |

---

## 2. Trazabilidad de Requisitos No Funcionales (`RNF`)

| ID | Área | Evidencia / Hallazgo Clave | Componente Responsable | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **RNF-001** | Latencia FTS | `BENCH-006A` (`P95 ≤ 0.705 ms` en `20k` docs) | `SEARCH-STRATEGY.md`, `DATA-ARCHITECTURE.md` | `VALIDADO_LAB` |
| **RNF-002** | Latencia Vectorial | `BENCH-005C4-E` (`P95 = 0.647 ms`, picos CFS `45–51 ms`) | `DATA-ARCHITECTURE.md`, `RESOURCE-BUDGETS.md` | `VALIDADO_LAB` |
| **RNF-003** | Latencia Híbrida RRF | Compuesto (no medido extremo a extremo aún) | `SEARCH-STRATEGY.md`, `ACCEPTANCE-CRITERIA.md` | `PENDIENTE_VAL` (`BENCH-010`) |
| **RNF-004** | Latencia Grafos 4 saltos | `BENCH-006A` (`P95 = 1.391 ms` / `0.232 ms` filtrado) | `ENTITY-RELATIONSHIPS.md` | `VALIDADO_LAB` |
| **RNF-005** | Umbral `Recall@10` | `BENCH-005C4-D/E` (`99.9–100 %` en clústeres; `89.3 %` en ruido) | `SEARCH-STRATEGY.md`, `ADR-010` (`≥ 95 %` med. / `≥ 90 %` mín.) | `VALIDADO_LAB` |
| **RNF-006** | Concurrencia | `BENCH-006B` (`890 TPS` RW en c4; satura en c8 bajo `0.5 CPU`) | `DATA-ARCHITECTURE.md`, `RESOURCE-BUDGETS.md` | `PARCIAL_LAB` (`ADR-007`) |
| **RNF-007 / 008** | Política 70 % / 75 % y cuotas | `RESOURCE-ANALYSIS.md`, incidencia `052954`, `OOMKilled=false` | `RESOURCE-BUDGETS.md`, `OBSERVABILITY.md` | `VALIDADO_LAB` |
| **RNF-009** | Almacenamiento en `D:` | `BENCH-007` (`D: 399.9 GiB` libres, VHDX en `D:`) | `LOCAL-DEVELOPMENT.md`, `DEPLOYMENT-ARCHITECTURE.md` | `VALIDADO_LAB` |
| **RNF-010..014** | Seguridad, privacidad, auditoría | Política Sec. 8 Maestro | `SECURITY-ARCHITECTURE.md` | `PENDIENTE_VAL` |
| **RNF-015** | Logs estructurados | — | `OBSERVABILITY.md` | `PENDIENTE_VAL` |
| **RNF-016** | Respaldo y restauración | Copia VHDX + SHA-256 `True` (sin prueba de restore) | `BACKUP-AND-RECOVERY.md` | `PENDIENTE_VAL` (`BENCH-009`) |
| **RNF-017 / 018** | Portabilidad y control costes IA | Regla Sec. 8.3 Maestro | `HYBRID-DEPLOYMENT.md`, `AI-ARCHITECTURE.md` (`ADR-011`, `ADR-012`) | `PENDIENTE_VAL` |
