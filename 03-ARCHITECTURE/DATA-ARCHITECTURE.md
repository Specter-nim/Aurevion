> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura de Datos (Data Architecture)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`POSTGRESQL-RESULTS.md`](../02-BENCHMARKS/POSTGRESQL-RESULTS.md) | [`VECTOR-SEARCH-RESULTS.md`](../02-BENCHMARKS/VECTOR-SEARCH-RESULTS.md) | [`ENTITY-RELATIONSHIPS.md`](../04-DATA/ENTITY-RELATIONSHIPS.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md)

---

## 1. Persistencia Unificada en PostgreSQL 17 + `pgvector` (`ADR-004`)

Toda la persistencia estructurada, semiestructurada (`JSONB`), búsqueda textual bilingüe (`tsvector`), grafos (`WITH RECURSIVE ... CYCLE`), búsqueda vectorial (`pgvector 1.0.0`) y bitácora de auditoría se consolida en una única instancia **PostgreSQL 17** para el MVP/V1. Los archivos binarios originales (PDF, CSV, JSON) se almacenan fuera de la base de datos (sistema de archivos en `D:` en local; bucket S3-compatible en híbrido), persistiendo en PostgreSQL solo su URI, hash `SHA-256`, metadatos y fragmentos indexables.

---

## 2. Dimensionamiento de Memoria y CPU Basado en Benchmarks

Los benchmarks locales demostraron que PostgreSQL 17 consumió un pico de solo **`29.55 MiB / 768 MiB` (`3.85 %`)** durante `BENCH-005C4-E` (`5 000 × 768 dim.`), pero sufrió **picos aislados de `45–51 ms` por *CFS throttling*** y saturación de escrituras entre 4 y 8 clientes (`890.83 TPS` → `811.79 TPS`) debido a la cuota conservadora de **`0.5 CPU`**.

### Perfiles de Configuración Propuestos

| Parámetro PostgreSQL / Contenedor | Perfil A: Laboratorio Restringido *(Medido)* | Perfil B: Desarrollo Local Integrado *(Aprobado — `ADR-007` / `Q-09`)* | Perfil C: Híbrido / VPS Linux V2 *(Hipótesis)* |
| :--- | :--- | :--- | :--- |
| **Cuota CPU Contenedor** | `0.5 CPU` | **`1.0 CPU`** *(mitiga CFS throttling en desarrollo)* | `2 – 4 vCPU` dedicados |
| **Límite RAM Contenedor** | `768 MiB` (sin swap) | **`1.5 GiB`** (sin swap adicional) | `8 – 16 GiB` |
| **`shared_buffers`** | `128 MB` | `384 MB` (~25 % de RAM) | `2 – 4 GB` |
| **`effective_cache_size`** | `512 MB` *(corregido Anexo 27/12)* | **`1GB`** (~67 % de RAM) | `6 – 12 GB` |
| **`work_mem`** | `4 MB` | `8 MB` | `16 – 32 MB` |
| **`maintenance_work_mem`** | `32 – 64 MB` | `128 MB` *(acelera builds HNSW)* | `512 MB – 1 GB` |
| **`max_connections`** | `20` | `30` (con pool en aplicación) | `100` (con PgBouncer si >50) |
| **`max_parallel_workers_per_gather`** | `0` | `1` (controlado) | `2` |
| **`statement_timeout`** | `60s` | `15s` interactivo / `60s` lotes | `10s` interactivo / `120s` lotes |

---

## 3. Proyección de Almacenamiento Vectorial y Relacional

Basado en la medición real de `BENCH-005C4-E` (`5 000 × 768 dim.` = `20 MB` tabla + `20 MB` índice HNSW = `40 MB`) y `BENCH-006A` (`20 000` docs FTS = `9.75 MB` total, GIN `1.37 MB`; `25 000` aristas = `3.56 MB`):

| Escala Estimada (`document_chunks` 768 dim.) | Tabla + HNSW (`float32`) | FTS + GIN + Ontología (est.) | Total BD Estimado (+30 % WAL/overhead) |
| :--- | :--- | :--- | :--- |
| **5 000 fragmentos** *(Medido)* | `40 MB` | `~15 MB` | `~75 MB` |
| **50 000 fragmentos** *(Piloto MVP est.)* | `~400 MB` | `~60 MB` | `~600 MB` |
| **250 000 fragmentos** *(V2 est.)* | `~2.0 GB` | `~250 MB` | `~3.0 GB` |
| **500 000 fragmentos** *(Híbrido est.)* | `~4.0 GB` | `~500 MB` | `~6.0 GB` |

*Nota:* Para escalas >`250 000` fragmentos, `pgvector` soporta cuantización escalar (`halfvec` de 16 bits), reduciendo el uso de disco y RAM de índices HNSW a la mitad previa validación de recall.

---

## 4. Estrategia de Migraciones y Gobernanza de Esquema

- **Migraciones declarativas y versionadas:** Una vez aprobado el stack (`Q-03`), todos los cambios de esquema se gestionarán mediante una herramienta estándar de migraciones (ej. **Alembic** en Python o **Flyway/Prisma/Drizzle** en TS), nunca por cambios manuales en la instancia.
- **Separación de roles en PostgreSQL:**
  - `aurevion_migrator`: propietario de esquemas, usado únicamente durante ejecución de migraciones.
  - `aurevion_app`: rol de ejecución de la aplicación con privilegios `SELECT/INSERT/UPDATE` en `core/docs/sec/ai`, **solo `INSERT/SELECT` en `audit`** (garantiza inmutabilidad `RNF-014`).
  - `aurevion_readonly`: rol para auditoría externa o herramientas de verificación.
- **Mantenimiento preventivo:** Configurar `autovacuum` afinado para tablas con alta rotación de metadatos/chunks y monitorear *bloat* de índices GIN y HNSW antes de pasar a V2.
