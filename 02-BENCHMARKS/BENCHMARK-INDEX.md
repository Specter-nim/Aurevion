# AUREVION — Índice Maestro de Benchmarks (Benchmark Index)

**Versión:** 1.0 (Consolidación Auditada)  
**Fecha:** 27 de diciembre de 2026  
**Regla de precedencia aplicada:** Los datos corregidos del anexo [`AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md`](../AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md) prevalecen sobre el documento maestro del 23/12/2026.  
**Repositorio local de evidencia primaria:** `D:\Aurevion-Benchmarks`

---

## 1. Matriz Maestra de Estado de Benchmarks

| ID Benchmark | Área Evaluada | Dataset / Escenario | Estado | Archivo(s) de Evidencia en `D:\Aurevion-Benchmarks` | Documento de Análisis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BENCH-005B V2** | Carga transaccional (`pgbench`) | Factor 1 (`100 000` cuentas), 1 cliente, 180 s, rate limit ~5 TPS | `COMPLETED` | `BENCH-005B-V2-20261219-133007-LOAD.txt` | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-005C1** | JSONB e índice GIN | `10 000` registros, `100` alto riesgo (1 % selectividad) | `COMPLETED` | `BENCH-005C1-20261220-021800.txt` | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-005C2** *(1.º intento)* | Entidades y relaciones | Preflight fallido: Docker Desktop no disponible | `REVIEW_REQUIRED` | `BENCH-005C2-20261220-120441.txt` | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-005C2 V2** | Entidades y relaciones (árbol) | `10 000` entidades / `9 999` relaciones, 4 saltos (`121` nodos incl. raíz) | `COMPLETED` | `BENCH-005C2-V2-20261220-121146.txt` | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-005C3** | Búsqueda textual bilingüe (FTS + GIN) | `10 000` docs (`5 000` ES / `5 000` EN) | `COMPLETED` | `BENCH-005C3-20261220-121541.txt` | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-005C4-B** | Vectores y búsqueda exacta (`pgvector`) | `5 000` vectores × `128` dim. (distancia coseno, `LIMIT 10`) | `COMPLETED` | `BENCH-005C4-B-20261220-161002.txt` | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-005C4-C** *(1.º intento)* | HNSW protegida (incidencia `052954`) | Interrumpida por cuota CPU contenedor (`49.26 %` de `0.5 CPU`) | `REVIEW_REQUIRED` | `BENCH-005C4-C-20261221-052954.txt` | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md), [`RESOURCE-ANALYSIS.md`](./RESOURCE-ANALYSIS.md) |
| **BENCH-005C4-C R01** | Exacta vs. HNSW (ruido uniforme) | `500` vec. × `128` dim., 20 consultas | `EXECUTION_COMPLETED` | `BENCH-005C4-C-R01-20261221-053741.{txt,csv,sql}` | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-005C4-C R02** | Exacta vs. HNSW (ruido uniforme) | `1 000` vec. × `128` dim., 200 consultas | `EXECUTION_COMPLETED` | `BENCH-005C4-C-R02-20261221-054421.{txt,csv,sql}` | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-005C4-C R03** | Exacta vs. HNSW (ruido uniforme) | `2 500` vec. × `128` dim., 200 consultas | `EXECUTION_COMPLETED` | `BENCH-005C4-C-R03-20261221-055021.{txt,csv,sql}` | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-005C4-D** | Exacta vs. HNSW vs. IVFFlat (clústeres) | `2 500` vec. × `128` dim., `25` clústeres | `COMPLETED` | Evidencia consolidada en Anexo 27/12 (`D:\Aurevion-Benchmarks`) | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-005C4-E** | Exacta vs. HNSW vs. IVFFlat (768 dim.) | `5 000` vec. × `768` dim., `50` clústeres | `COMPLETED` | Evidencia consolidada en Anexo 27/12 (`D:\Aurevion-Benchmarks`) | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) |
| **BENCH-006A** | Grafos con `CYCLE` + FTS combinado | `10k` ent./`25k` aristas con ciclos + `20k` docs bilingües con filtros | `COMPLETED` | Evidencia consolidada en Anexo 27/12 (`D:\Aurevion-Benchmarks`) | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-006B** | Concurrencia `pgbench` sin rate limit | `RO_c4_j2`, `RW_c4_j2`, `RW_c8_j2` (15 s/caso bajo `0.5 CPU`) | `COMPLETED` | Evidencia consolidada en Anexo 27/12 (`D:\Aurevion-Benchmarks`) | [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md) |
| **BENCH-007** | Auditoría de infraestructura e IA local | Hardware, discos, inventario Docker solo lectura, GPU, Python/PyTorch/Ollama | `COMPLETED` | Evidencia consolidada en Anexo 27/12 (`D:\Aurevion-Benchmarks`) | [`HARDWARE-INVENTORY.md`](./HARDWARE-INVENTORY.md), [`LOCAL-ENVIRONMENT.md`](./LOCAL-ENVIRONMENT.md) |
| **BENCH-008** | Inferencia y embeddings locales en GPU (`Ollama 0.40.26`) | `nomic-embed-text` (`768`d, warm `18 ms`) + `llama3.1:8b` (warm `1 642 ms`, `111.45 tok/s`, `60.1 %` VRAM) | `COMPLETED` | Evidencia consolidada en Fase 7 (`28/12/2026`) | [`BENCH-008-OLLAMA-RTX5070.md`](./BENCH-008-OLLAMA-RTX5070.md) |
| **BENCH-009** *(propuesto)* | Prueba de restauración de respaldo | Restauración controlada de `docker_data_backup.vhdx` / `pg_dump` en entorno aislado | `PENDING` | Solo existe verificación SHA-256 de copia, no restauración | [`BACKUP-AND-RECOVERY.md`](../05-OPERATIONS/BACKUP-AND-RECOVERY.md) |
| **BENCH-010** *(propuesto)* | Escala media y búsqueda híbrida RRF | `25k–50k` vectores `768` dim. + FTS + RLS + cuota `1.0–1.5 CPU` | `PENDING` | Pendiente de aprobación de arquitectura y cuota | [`ACCEPTANCE-CRITERIA.md`](../06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md) |

---

## 2. Reglas de Interpretación de la Evidencia

1. **No extrapolación a producción:** Todas las métricas de este índice corresponden al hardware local y al contenedor restringido (`0.5 CPU`, `768 MiB RAM`). No representan SLA garantizados en producción.
2. **Conservación de incidencias:** Las ejecuciones marcadas como `REVIEW_REQUIRED` (`BENCH-005C2` 1.º intento y `BENCH-005C4-C` intento `052954`) se conservan intactas para trazabilidad y nunca se mezclan con resultados válidos.
3. **Correcciones históricas aplicadas:** Todas las cifras reflejan las correcciones auditadas del 27/12/2026 (CPU i5-12400, VHDX en `D:`, rate limit de `BENCH-005B V2`, selectividad 1 % de `BENCH-005C1`, `121` nodos en `BENCH-005C2 V2`, causa raíz de `052954`, RAM exacta de `R02/R03` y ajuste `effective_cache_size = '512MB'`).

---

## 3. Navegación de la Carpeta `02-BENCHMARKS/`

- [`HARDWARE-INVENTORY.md`](./HARDWARE-INVENTORY.md): Especificaciones verificadas de CPU, placa base, RAM, GPU, almacenamiento y perfil de reposo.
- [`LOCAL-ENVIRONMENT.md`](./LOCAL-ENVIRONMENT.md): Windows, WSL2, Docker Desktop, ubicación de VHDX, límites del contenedor, inventario de solo lectura y runtimes de IA.
- [`POSTGRESQL-RESULTS.md`](./POSTGRESQL-RESULTS.md): Resultados transaccionales, concurrencia, JSONB/GIN, grafos recursivos con `CYCLE` y búsqueda textual bilingüe.
- [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md): Análisis completo de `pgvector` (Exacta, HNSW, IVFFlat, 128 vs. 768 dim., recall y memoria).
- [`RESOURCE-ANALYSIS.md`](./RESOURCE-ANALYSIS.md): Líneas base del host, auditoría de procesos Windows, política 70 % / 75 % y análisis de incidentes.
