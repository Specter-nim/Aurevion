# AUREVION — Registro de Decisiones Cerradas (`Q-01` a `Q-14`)

**Versión:** 2.0 (Cerrado)  
**Fecha de aprobación:** 27 de diciembre de 2026  
**Estado:** `APROBADO` — Todas las decisiones cerradas por el propietario (Gates 1–4 habilitados).  
**Documentos relacionados:** [`DECISION-LOG.md`](./DECISION-LOG.md) | [`PROJECT-CHARTER.md`](./PROJECT-CHARTER.md) | [`VISION-AND-SCOPE.md`](./VISION-AND-SCOPE.md)

---

## Tabla Maestra de Decisiones Aprobadas (`Q-01` a `Q-14`)

| ID | Prioridad | Área / ADR | Estado | Decisión Final Aprobada por el Propietario | Documentos Actualizados |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Q-01** | **CRÍTICA** | Alcance / Negocio (`ADR-013`) | `APROBADA` | **Opción A:** Debida diligencia / riesgo de terceros y proveedores (**KYC/Compliance**) con trazabilidad de entidades, relaciones con ciclos y documentos de evidencia. | `VISION-AND-SCOPE.md`, `FUNCTIONAL-REQUIREMENTS.md`, `DOMAIN-MODEL.md` |
| **Q-02** | **CRÍTICA** | Datos / Volumen (`ADR-004`) | `APROBADA` | Piloto **≤ 50 000 entidades / 200 000 aristas / 50 000 documentos**; proyección 12 meses **≤ 500 000 documentos**. PostgreSQL 17 + `pgvector` cubre V1 completo. | `NON-FUNCTIONAL-REQUIREMENTS.md`, `DATA-ARCHITECTURE.md`, `SEARCH-STRATEGY.md` |
| **Q-03** | **CRÍTICA** | Stack Tecnológico (`ADR-009`) | `APROBADA` | **Opción 1:** Backend en **Python (FastAPI)** + Frontend en **TypeScript (React / Next.js con `pnpm`)**. | `LOGICAL-ARCHITECTURE.md`, `LOCAL-DEVELOPMENT.md`, `PHASES.md` |
| **Q-04** | **CRÍTICA** | Búsqueda Vectorial (`ADR-010`) | `APROBADA` | `Recall@10` **≥ 95 % medio** y **≥ 90 % mínimo**, ajustando `hnsw.ef_search` entre `40` y `120`. | `NON-FUNCTIONAL-REQUIREMENTS.md`, `VECTOR-SEARCH-RESULTS.md`, `SEARCH-STRATEGY.md` |
| **Q-05** | **CRÍTICA** | Embeddings (`ADR-010`) | `APROBADA` | **Opción C:** **`768` dimensiones** por defecto con tabla/columna versionada por modelo (`document_embeddings`), usando embeddings multilingües open-source (`nomic-embed-text` o `multilingual-e5-base`). | `DATA-ARCHITECTURE.md`, `AI-ARCHITECTURE.md`, `SEARCH-STRATEGY.md`, `ENTITY-RELATIONSHIPS.md` |
| **Q-06** | **CRÍTICA** | IA y Costes (`ADR-011`) | `APROBADA` | **Opción A/C:** *Local-first* con adaptador desacoplado de proveedor (**coste API = \$0 en desarrollo**; interfaz lista para `Ollama`/CUDA en `RTX 5070` tras ejecutar `BENCH-008`, y opcionalmente API externa con tope estricto en despliegue híbrido). | `AI-ARCHITECTURE.md`, `RESOURCE-BUDGETS.md`, `HYBRID-DEPLOYMENT.md` |
| **Q-07** | **ALTA** | Seguridad / Privacidad (`ADR-014`) | `APROBADA` | Datos **confidenciales empresariales / PII restringido**. Procesamiento local por defecto; prohibido enviar fragmentos sensibles a APIs externas sin anonimización o aprobación explícita. | `SECURITY-ARCHITECTURE.md`, `DATA-LIFECYCLE.md`, `AI-ARCHITECTURE.md` |
| **Q-08** | **ALTA** | Despliegue Híbrido (`ADR-012`) | `APROBADA` | **Opción A:** **Docker Compose en VPS / servidor Linux** + entorno local (cero *vendor lock-in*, compatible con migración a nube pública en V2). | `DEPLOYMENT-ARCHITECTURE.md`, `HYBRID-DEPLOYMENT.md` |
| **Q-09** | **ALTA** | Operación Local (`ADR-007`) | `APROBADA` | Aprobada evaluación controlada de aumento para desarrollo integrado: **WSL2 a `4 CPUs / 6 GB RAM`** y **PostgreSQL dev a `1.0 CPU / 1.5 GiB RAM`** (`effective_cache_size = 1GB`), manteniendo siempre ≤ `70 %` sostenido / `75 %` corte preventivo en el host. | `RESOURCE-BUDGETS.md`, `DATA-ARCHITECTURE.md`, `LOCAL-DEVELOPMENT.md` |
| **Q-10** | **ALTA** | Multitenancy (`ADR-015`) | `APROBADA` | Operación **monotenant en MVP**, con columna **`tenant_id` obligatoria** en todas las tablas del dominio desde el día 1 (preparado para Row-Level Security en V2). | `ACTORS-AND-ROLES.md`, `ENTITY-RELATIONSHIPS.md`, `SECURITY-ARCHITECTURE.md` |
| **Q-11** | **ALTA** | Autonomía Agentes IA (`ADR-016`) | `APROBADA` | **Solo lectura y generación de borradores** (`agent_drafts`) con aprobación humana obligatoria (*Human-in-the-Loop*) antes de persistir cambios. | `ACTORS-AND-ROLES.md`, `FUNCTIONAL-REQUIREMENTS.md`, `AI-ARCHITECTURE.md` |
| **Q-12** | **MEDIA** | Respaldos RPO/RTO (`ADR-017`) | `APROBADA` | **Local:** respaldo diario `pg_dump` comprimido + `SHA-256` en `D:` (RPO ≤ `24 h`, RTO ≤ `1 h`). **Híbrido:** PITR con WAL (RPO ≤ `15 min`). | `BACKUP-AND-RECOVERY.md`, `NON-FUNCTIONAL-REQUIREMENTS.md` |
| **Q-13** | **MEDIA** | Fuzzy Search / Sinónimos (`ADR-018`) | `APROBADA` | **Diferido a Fase 2** (`pg_trgm` y diccionario de sinónimos tras benchmark dedicado previo). | `FUNCTIONAL-REQUIREMENTS.md`, `SEARCH-STRATEGY.md` |
| **Q-14** | **MEDIA** | Licencia y Repositorio (`ADR-019`) | `APROBADA` | **Producto propietario/privado** (evitar dependencias GPL estrictas; priorizar `MIT` / `Apache 2.0` / `BSD`). Control de Git estrictamente manual. | `PROJECT-CHARTER.md`, `LOCAL-DEVELOPMENT.md` |

---

## Estado de Cierre

Las 14 decisiones han sido transferidas como ADRs formales con estado `APROBADO` en [`DECISION-LOG.md`](./DECISION-LOG.md) y propagadas a toda la documentación del proyecto. No existen bloqueos abiertos para iniciar la Fase 1.
