# AUREVION — Resultados de Benchmarks PostgreSQL 17 (Relacional, JSONB, Grafos y FTS)

**Versión:** 1.0 (Consolidado y Corregido al 27/12/2026)  
**Fecha:** 27 de diciembre de 2026  
**Entorno de prueba:** PostgreSQL `17.12` en contenedor `aurevion-bench-pgvector` limitado a **`0.5 CPU`** y **`768 MiB RAM`** (sin swap adicional).  
**Documentos relacionados:** [`BENCHMARK-INDEX.md`](./BENCHMARK-INDEX.md) | [`VECTOR-SEARCH-RESULTS.md`](./VECTOR-SEARCH-RESULTS.md) | [`ENTITY-RELATIONSHIPS.md`](../04-DATA/ENTITY-RELATIONSHIPS.md)

> **Advertencia de interpretación:** Todos los resultados reflejan el comportamiento del motor bajo una cuota deliberadamente conservadora de `0.5 CPU` y `768 MiB RAM` sobre datasets sintéticos controlados. No deben extrapolarse directamente como garantías de producción.

---

## 1. Carga Transaccional y Concurrencia (`pgbench`)

### 1.1 `BENCH-005B V2` — Carga Controlada con Rate Limit (`COMPLETED`)
- **Configuración:** `TPC-B (sort of)`, scaling factor `1` (`100 000` cuentas generadas en `0.27 s`), `1` cliente, `1` thread, duración `180 s`, modo `simple`, **con límite de tasa (~5 TPS)** (`rate limit schedule lag: avg 0.420 ms` — corrección del Anexo 27/12).
- **Resultados:** `942` transacciones procesadas, `0` fallidas, `0` omitidas, `0` por encima de `1 000 ms`, latencia media **`2.419 ms`** (desv. est. `0.601 ms`), **`5.233585 TPS`**.
- **Lectura técnica:** Valida estabilidad transaccional sin errores durante 3 minutos; al estar limitada a ~5 TPS y 1 cliente, no mide techo de concurrencia.

### 1.2 `BENCH-006B` — Concurrencia sin Rate Limit (`COMPLETED`)
- **Configuración:** `15 s` por caso, sin rate limit, bajo cuota de `0.5 CPU`.

| Caso de Carga | Tipo | Clientes (`-c`) | Threads (`-j`) | TPS (sin conexión inicial) | Latencia Media | Observación |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`RO_c4_j2`** | Solo Lectura (RO) | `4` | `2` | **`18 114.57 TPS`** | **`0.221 ms`** | Altísimo margen en lecturas concurrentes incluso con `0.5 CPU`. |
| **`RW_c4_j2`** | Lectura/Escritura (RW) | `4` | `2` | **`890.83 TPS`** | **`4.490 ms`** | Rendimiento sólido de escritura bajo cuota estricta. |
| **`RW_c8_j2`** | Lectura/Escritura (RW) | `8` | `2` | **`811.79 TPS`** | **`9.855 ms`** | **Punto de saturación de escritura** para `0.5 CPU` (TPS cae -8.9 % y latencia se duplica >2×). |

**Cierre de contenedor (`BENCH-006B`):** `Status=exited`, `ExitCode=0`, `OOMKilled=false` *(nota de auditoría: corrige el marcador literal `$inspect` presente en el borrador del anexo del 27/12/2026)*.

**Hallazgo clave para arquitectura (`ADR-007`):** Bajo `0.5 CPU`, PostgreSQL 17 maneja lecturas con enorme holgura (>18k TPS), pero la contención de escritura satura entre 4 y 8 clientes simultáneos. Sumado a los picos aislados de `45–51 ms` por *CFS throttling* observados en `BENCH-005C4-E`, se aprobó en `ADR-007` (`Q-09`) evaluar el perfil de desarrollo integrado en **`1.0 CPU` y `1.5 GiB RAM`** (`effective_cache_size = 1GB`).

---

## 2. Documentos JSONB e Indexación GIN (`BENCH-005C1` — `COMPLETED`)

- **Dataset (corregido en Anexo 27/12):** `10 000` registros JSONB, **`100` registros de alto riesgo** (`{"risk":"high"}`, selectividad real **`1 %`**, coherente con `Rows Removed by Filter: 9900`).
- **Comparativa de plan y latencia:**

| Escenario | Plan de Ejecución | Filas Descartadas | Tiempo de Ejecución |
| :--- | :--- | :--- | :--- |
| **Sin índice GIN** | `Seq Scan on bench_jsonb` | `9 900` | `1.513 ms` |
| **Con índice GIN** | `Bitmap Index Scan` + `Bitmap Heap Scan` | `0` (filtrado en índice) | **`~0.077 ms`** (~19.6× más rápido) |

- **Lectura técnica:** Confirma viabilidad de atributos semiestructurados (`JSONB` + `GIN`) para metadatos extensibles de entidades y documentos en la ontología de AUREVION, recordando que la ganancia depende de la selectividad y conlleva coste de escritura/almacenamiento.

---

## 3. Entidades, Relaciones y Grafos Recursivos

### 3.1 Incidencia Previa (`BENCH-005C2`, 1.º intento — `REVIEW_REQUIRED`)
- Archivo `BENCH-005C2-20261220-120441.txt`: abortado en preflight porque Docker Desktop no estaba operativo. Conservado como incidencia, excluido de métricas.

### 3.2 `BENCH-005C2 V2` — Grafo en Árbol (`COMPLETED`)
- **Dataset:** `10 000` entidades (`784 kB`), `9 999` relaciones (`1 024 kB`), índice en origen creado en `3.650 ms`. Inserciones: `17.305 ms` (entidades) y `135.337 ms` (relaciones).
- **Recorrido recursivo (corrección Anexo 27/12):** Profundidad 0 = `1` (raíz), 1 = `3`, 2 = `9`, 3 = `27`, 4 = `81` → **`121` nodos totales incluyendo raíz** (`120` descendientes en profundidades 1–4).
- **Tiempos medidos (3 ejecuciones):** `0.153 ms`, `0.204 ms`, `0.184 ms`.

### 3.3 `BENCH-006A` (Parte Grafo) — Grafos con Ciclos Reales y `CYCLE` (`COMPLETED`)
- **Dataset:** `10 000` entidades / `25 000` aristas con ciclos reales (`3 560 kB` totales), recorrido mediante `WITH RECURSIVE` y la **cláusula nativa `CYCLE` de PostgreSQL 17**.

| Consulta de Grafo (`BENCH-006A`) | Nodos Alcanzados (Prom.) | Latencia Media | Latencia P95 |
| :--- | :--- | :--- | :--- |
| **4 saltos — todas las relaciones (`CYCLE`)** | `229.6` nodos | **`0.993 ms`** | **`1.391 ms`** |
| **4 saltos — filtrado por tipo de relación y riesgo** | Subgrafo filtrado | **`0.075 ms`** | **`0.232 ms`** |

- **Lectura técnica:** Demuestra que PostgreSQL 17 resuelve recorridos de hasta 4 saltos con prevención nativa de ciclos en torno a `~1 ms` (y sub-milisegundo con filtros de negocio). Esto fundamenta `ADR-004`: **no se requiere una base de datos de grafos dedicada para el MVP**. Queda pendiente validar escalas de millones de aristas y grafos hiperdensos en fases posteriores.

---

## 4. Búsqueda Textual Bilingüe (FTS + GIN)

### 4.1 `BENCH-005C3` — Búsqueda Bilingüe Base (`COMPLETED`)
- **Dataset:** `10 000` documentos (`5 000` `spanish` / `5 000` `english`), índice GIN `672 kB`, tamaño total `3 032 kB`. Validación funcional de plurales/variaciones: `50/50` coincidencias en ambos idiomas.
- **Sin índice GIN (`Seq Scan`, 9 950 filas descartadas):** Español `1.100–1.204 ms`; Inglés `1.064–1.261 ms`.
- **Con índice GIN (`Bitmap Index Scan`):** Español **`0.056–0.134 ms`**; Inglés **`0.028–0.096 ms`**.

### 4.2 `BENCH-006A` (Parte FTS) — Búsqueda Combinada con Filtros y Ranking (`COMPLETED`)
- **Dataset:** `20 000` documentos bilingües (`9 752 kB` / `9.75 MB` tabla+índices, índice GIN `1 368 kB` / `1.37 MB`). Consulta con **`ts_rank_cd` + filtros estructurados**.

| Idioma (`BENCH-006A`) | Latencia Media | Latencia P95 | Nota sobre Media vs. P95 |
| :--- | :--- | :--- | :--- |
| **Español (`spanish`)** | **`0.380 ms`** | **`0.705 ms`** | Sub-milisegundo consistente con ranking y filtros. |
| **Inglés (`english`)** | **`1.270 ms`** | **`0.501 ms`** | Media superior al P95 por picos aislados (*outliers*) atribuibles a *CFS throttling* (`0.5 CPU`). |

- **Recursos medidos en `BENCH-006A`:** Host `18 %–57 %` CPU, `59.9 %` RAM; pico de RAM del contenedor **`18.07 MiB / 768 MiB` (`2.35 %`)**.

---

## 5. Conclusiones Consolidadas de PostgreSQL 17

1. **Capacidad multimodelo verificada:** En una sola instancia PostgreSQL 17.12 con `18–30 MiB` de RAM activa en contenedor, se resolvieron consultas relacionales, JSONB/GIN, grafos con ciclos y búsqueda textual bilingüe por debajo de `1.5 ms` P95 en las escalas probadas.
2. **Cuello de botella identificado:** El factor limitante observado no fue la memoria ni el motor SQL, sino la cuota de `0.5 CPU` (causante de *CFS throttling* en picos y saturación de escrituras en 8 clientes concurrentes).
3. **Brechas pendientes para escalas mayores:** Evaluar `pg_trgm` (typos), sinónimos de negocio, impacto de índices múltiples en tasas altas de escritura, *autovacuum*/WAL y particionamiento a >100 000 documentos.
