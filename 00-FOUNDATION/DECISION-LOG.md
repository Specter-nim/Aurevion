# AUREVION — Registro de Decisiones de Arquitectura (ADR / Decision Log)

**Versión:** 2.0 (Consolidación Final — Gates 1–4 Aprobados)  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO`  
**Documentos relacionados:** [`PROJECT-CHARTER.md`](./PROJECT-CHARTER.md) | [`OPEN-QUESTIONS.md`](./OPEN-QUESTIONS.md) | [`BENCHMARK-INDEX.md`](../02-BENCHMARKS/BENCHMARK-INDEX.md)

---

## Índice de ADRs Aprobados

| ID | Título | Estado | Categoría | Origen |
| :--- | :--- | :---: | :--- | :--- |
| **ADR-001** | Enfoque local-first con proyección híbrida y herramientas gratuitas/open-source | `APROBADO` | Gobierno / Estrategia | Sec. 2.1 Maestro |
| **ADR-002** | Política de utilización de recursos del host (≤ 70 % sostenido / 75 % corte) | `APROBADO` | Operación / Seguridad | Sec. 2.2 Maestro |
| **ADR-003** | Ubicación de datos de proyecto y Docker en unidad `D:` sin borrado histórico | `APROBADO` | Infraestructura Local | Sec. 5.2 y 6.7 Maestro |
| **ADR-004** | Persistencia unificada V1 en PostgreSQL 17 + `pgvector` (sin motores externos) | `APROBADO` | Datos / Arquitectura | Benchmarks + `Q-02` |
| **ADR-005** | Estrategia vectorial: HNSW por defecto en 768 dim., IVFFlat solo para lotes estáticos | `APROBADO` | Datos / Búsqueda | `BENCH-005C4-D/E` |
| **ADR-006** | Arquitectura de aplicación: Monolito Modular preparado para evolución | `APROBADO` | Arquitectura Lógica | Sec. 24 Maestro |
| **ADR-007** | Presupuesto local de desarrollo integrado: WSL2 `4 CPUs / 6 GB` y PG dev `1.0 CPU / 1.5 GiB` | `APROBADO` | Operación / Rendimiento | `BENCH-006B`, `C4-E`, `Q-09` |
| **ADR-008** | Capa de IA desacoplada por adaptadores (`LLMProvider` / `EmbeddingProvider`) | `APROBADO` | IA / Agentes | `BENCH-007`, `Q-06` |
| **ADR-009** | Stack tecnológico MVP: Python (`FastAPI`) + TypeScript (`React / Next.js` con `pnpm`) | `APROBADO` | Implementación | `Q-03` |
| **ADR-010** | Umbral `Recall@10` (≥ 95 % med. / ≥ 90 % mín.) y embeddings `768` dim. versionados | `APROBADO` | Datos / Búsqueda | `Q-04`, `Q-05` |
| **ADR-011** | Estrategia IA local-first (\$0 API en dev; `Ollama`/CUDA tras `BENCH-008`; API con tope en híbrido) | `APROBADO` | IA / Costes | `Q-06` |
| **ADR-012** | Despliegue híbrido V2: Docker Compose en VPS/Linux + local (cero *vendor lock-in*) | `APROBADO` | Despliegue / Costes | `Q-08` |
| **ADR-013** | Vertical piloto MVP: Debida diligencia / riesgo de terceros y proveedores (KYC/Compliance) | `APROBADO` | Negocio / Alcance | `Q-01` |
| **ADR-014** | Privacidad: Datos confidenciales/PII procesados en local; prohibido envío externo sin anonimización | `APROBADO` | Seguridad / Privacidad | `Q-07` |
| **ADR-015** | Modelo de tenencia: Monotenant MVP con `tenant_id` obligatorio desde día 1 (listo para RLS V2) | `APROBADO` | Datos / Seguridad | `Q-10` |
| **ADR-016** | Autonomía de agentes IA: Solo lectura y borradores (`agent_drafts`) con aprobación HITL | `APROBADO` | IA / Seguridad | `Q-11` |
| **ADR-017** | Política de respaldos: `pg_dump` diario + SHA-256 en `D:` (local) y WAL/PITR (híbrido) | `APROBADO` | Operación / DR | `Q-12` |
| **ADR-018** | Búsqueda difusa (`pg_trgm`) y diccionario de sinónimos diferidos a Fase 2 tras benchmark | `APROBADO` | Búsqueda / Alcance | `Q-13` |
| **ADR-019** | Licencia propietaria/privada: evitar dependencias GPL estrictas (priorizar MIT/Apache 2.0/BSD) | `APROBADO` | Gobierno / Legal | `Q-14` |

---

## Detalle de ADRs Técnicos Clave

### ADR-001 a ADR-003: Gobierno, Política 70 %/75 % y Unidad `D:`
- **Estado:** `APROBADO`
- **Resumen:** Desarrollo *local-first* con herramientas gratuitas y escalables, techo sostenido ≤ `70 %` (corte preventivo en `75 %`) sobre el host `i5-12400` / `32 GB` / `RTX 5070`, todos los artefactos y datos de AUREVION en `D:` (`399.9 GiB` libres), preservación total de recursos Docker históricos y control manual de Git.

### ADR-004: Persistencia Unificada en PostgreSQL 17 + `pgvector`
- **Estado:** `APROBADO` (`Q-02`)
- **Evidencia:** `BENCH-005C1` (`~0.077 ms` JSONB+GIN), `BENCH-006A` (`0.993 ms` media / `1.391 ms` P95 en 4 saltos con `CYCLE`; `0.380–1.270 ms` FTS bilingüe), `BENCH-005C4-E` (`0.418 ms` media / `0.647 ms` P95 / `100 %` recall en `768` dim.).
- **Decisión:** PostgreSQL 17 + `pgvector` cubre el volumen piloto (≤ `50 000` entidades / `200 000` aristas / `50 000` documentos) y la proyección a 12 meses (≤ `500 000` documentos) sin introducir motores externos.

### ADR-005 y ADR-010: Indexación Vectorial, Recall y Embeddings Versionados
- **Estado:** `APROBADO` (`Q-04`, `Q-05`)
- **Decisión:** Esquema en **`768` dimensiones** con tabla `document_embeddings` versionada por `model_name`/`model_version`. Índice **HNSW** (`m=16, ef_construction=64, ef_search=40..120`) por defecto para colecciones dinámicas e **IVFFlat** reservado a lotes estáticos. Umbral mínimo aprobado: **`Recall@10` ≥ 95 % medio y ≥ 90 % mínimo**, utilizando embeddings multilingües open-source (`nomic-embed-text` o `multilingual-e5-base`).

### ADR-006 y ADR-009: Monolito Modular y Stack Tecnológico MVP
- **Estado:** `APROBADO` (`Q-03`, `Q-14`)
- **Decisión:** Monolito modular en **Python 3.13 + FastAPI** (MIT) con dependencias permisivas (`Pydantic` MIT, `SQLAlchemy` MIT, `asyncpg` Apache 2.0, `uvicorn` BSD, `pytest` MIT — evitando dependencias GPL estrictas según `ADR-019`) y Frontend en **TypeScript (React / Next.js con `pnpm`)**.

### ADR-007: Presupuesto de Recursos de Desarrollo Local
- **Estado:** `APROBADO` (`Q-09`)
- **Decisión:** Evaluar de forma controlada el perfil de desarrollo integrado con WSL2 en `4 CPUs / 6 GB RAM` y el contenedor `aurevion-dev-postgres` en **`1.0 CPU / 1.5 GiB RAM`** (`effective_cache_size = 1GB`, `shared_buffers = 384MB`, `work_mem = 8MB`, `maintenance_work_mem = 128MB`) para mitigar el *CFS throttling* (`45–51 ms`) y la saturación de escritura observados en `0.5 CPU`, respetando siempre el techo del `70 %/75 %` del host.

### ADR-008, ADR-011, ADR-014 y ADR-016: IA Local-First, Privacidad y Agentes HITL
- **Estado:** `APROBADO` (`Q-06`, `Q-07`, `Q-11`)
- **Decisión:** Adaptadores desacoplados (`LLMProvider`, `EmbeddingProvider`) con coste API = **\$0** en desarrollo. Procesamiento local por defecto para datos confidenciales/PII; prohibido enviar fragmentos sensibles a APIs externas sin anonimización o aprobación explícita. Inferencia GPU local en `RTX 5070` habilitable tras validar `BENCH-008`. Los agentes operan exclusivamente en **solo lectura y generación de borradores (`agent_drafts`)** con aprobación humana obligatoria (*HITL*).

### ADR-012, ADR-013, ADR-015, ADR-017, ADR-018 y ADR-019: Alcance, Tenencia, Despliegue y Operación
- **Estado:** `APROBADO` (`Q-01`, `Q-08`, `Q-10`, `Q-12`, `Q-13`, `Q-14`)
- **Decisión:** Caso piloto **KYC/Compliance** (debida diligencia y riesgo de terceros/proveedores); operación **monotenant** en MVP con `tenant_id` obligatorio en todas las tablas del dominio (preparado para RLS en V2); despliegue híbrido V2 mediante **Docker Compose en VPS/Linux + local**; respaldos locales `pg_dump` diario + `SHA-256` en `D:` (RPO ≤ 24 h / RTO ≤ 1 h) e híbridos WAL/PITR (RPO ≤ 15 min); `pg_trgm`/sinónimos diferidos a Fase 2; licencia propietaria/privada con Git manual.
