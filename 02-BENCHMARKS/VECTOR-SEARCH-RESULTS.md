# AUREVION — Resultados de Búsqueda Vectorial (`pgvector 1.0.0`)

**Versión:** 1.0 (Consolidado y Corregido al 27/12/2026)  
**Fecha:** 27 de diciembre de 2026  
**Entorno de prueba:** PostgreSQL `17.12` + `pgvector 1.0.0` (`vector_cosine_ops`), contenedor limitado a `0.5 CPU` y `768 MiB RAM` (`effective_cache_size = '512MB'` en `C4-D`/`C4-E`, `maintenance_work_mem = '32MB'`, `jit = off`, workers paralelos `0`).  
**Documentos relacionados:** [`BENCHMARK-INDEX.md`](./BENCHMARK-INDEX.md) | [`SEARCH-STRATEGY.md`](../04-DATA/SEARCH-STRATEGY.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Resumen Comparativo Consolidado

| Benchmark | Dataset | Distribución | Método / Parámetros | Build | Tamaño Índice | Media | P95 | Recall@10 (Med. / Mín.) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **C4-B** | `5 000 × 128` | Sintética | Exacta (`Seq Scan`) | — | — (`2 864 kB` tabla) | `1.148–1.478 ms` | — | `100 %` (ref.) |
| **C4-C R01** | `500 × 128` | Uniforme `[0,1)` | Exacta / HNSW (`ef=40`) | `75.3 ms` | `416 kB` | `0.222` / `0.279 ms` | `0.317` / `0.386 ms` | `100 %` / `100 %` |
| **C4-C R02** | `1 000 × 128` | Uniforme `[0,1)` | Exacta / HNSW (`ef=40`) | `202.3 ms` | `816 kB` | `0.296` / `0.332 ms` | `0.490` / `0.510 ms` | `97.75 %` / `80 %` |
| **C4-C R03** | `2 500 × 128` | Uniforme `[0,1)` | Exacta / HNSW (`ef=40`) | `687.3 ms` | `2 040 kB` | `0.553` / `0.431 ms` | `0.806` / `0.616 ms` | `89.30 %` / `60 %` |
| **C4-D** | `2 500 × 128` | **25 clústeres** | Exacta | — | — | `0.369 ms` | `0.553 ms` | `100 %` |
| **C4-D** | `2 500 × 128` | **25 clústeres** | HNSW (`ef=40`) | `576.9 ms` | `2 040 kB` | `0.074 ms` | `0.119 ms` | `99.90 %` / `90 %` |
| **C4-D** | `2 500 × 128` | **25 clústeres** | HNSW (`ef=80/120`) | `576.9 ms` | `2 040 kB` | — | — | **`100 %` / `100 %`** |
| **C4-D** | `2 500 × 128` | **25 clústeres** | IVFFlat (`lists=50, probes=5..20`) | `18.0 ms` | `1 520 kB` | `0.026–0.058 ms` | `0.043–0.095 ms` | **`100 %` / `100 %`** |
| **C4-E** | `5 000 × 768` | **50 clústeres** | Exacta | — | — (`20 MB` tabla) | `23.344 ms` | `60.952 ms` | `100 %` |
| **C4-E** | `5 000 × 768` | **50 clústeres** | **HNSW (`ef=80`)** | **`2 011.2 ms`** | **`20 MB`** | **`0.418 ms`** | **`0.647 ms`** | **`100 %` / `100 %`** |
| **C4-E** | `5 000 × 768` | **50 clústeres** | **IVFFlat (`lists=70, probes=5`)** | **`299.9 ms`** | **`20 MB`** | **`0.335 ms`** | **`0.596 ms`** | **`100 %` / `100 %`** |

---

## 2. Análisis Técnico por Hallazgo

### 2.1 Efecto de la Distribución de Datos en el Recall (`C4-C` vs. `C4-D`)
- En **`BENCH-005C4-C` (R01–R03)**, los vectores fueron generados con ruido uniforme en `[0, 1)`. En espacios de alta dimensión sin estructura semántica, las distancias entre puntos tienden a concentrarse (*curse of dimensionality*), lo que provocó una caída de `Recall@10` en HNSW (`ef_search=40`) desde `100 %` (`500` vec.) hasta `89.30 %` medio / `60 %` mínimo (`2 500` vec.).
- En **`BENCH-005C4-D`**, al introducir una distribución realista de **`25` clústeres** (comparable a embeddings reales de texto con agrupación semántica), HNSW con exactamente el mismo tamaño (`2 500 × 128`) y `ef_search=40` saltó a **`99.90 %` de recall medio** (`90 %` mín.) y `0.074 ms` de latencia media, alcanzando **`100 %` de recall** con `ef_search=80` y `120`.
- **Conclusión:** La degradación de `C4-C R03` era un artefacto del ruido uniforme sin clústeres, no un defecto de `pgvector`. Sin embargo, valida la regla de **medir siempre el recall real sobre embeddings del dominio** antes de fijar `ef_search`.

### 2.2 Efecto de la Dimensionalidad Realista (`128` vs. `768` dim. en `BENCH-005C4-E`)
Los modelos de embeddings modernos estándar operan típicamente en `768` dimensiones (o más). Al escalar de `128` a `768` dimensiones con `5 000` vectores (`50` clústeres):
- **Búsqueda exacta:** La latencia se dispara a **`23.344 ms` media / `60.952 ms` P95** (ya no es competitiva frente a índices aproximados).
- **HNSW (`m=16, ef_construction=64, ef_search=80`):** **`0.418 ms` media / `0.647 ms` P95** (~**55.8× más rápida** que la búsqueda exacta en media y ~**94.2×** en P95) manteniendo **`100 %` de recall**.
- **IVFFlat (`lists=70, probes=5`):** **`0.335 ms` media / `0.596 ms` P95** con **`100 %` de recall** y un tiempo de construcción **6.7× más rápido** (`299.9 ms` vs. `2 011.2 ms` en HNSW).

### 2.3 Consumo de Memoria y Almacenamiento
- En `BENCH-005C4-E` (`5 000 × 768 dim.`): la tabla ocupa `20 MB` y cada índice ocupa `20 MB` (`40 MB` totales para tabla + 1 índice).
- **Regla empírica de dimensionamiento (768 dim., `float32`):** ~`8 MB` por cada `1 000` vectores considerando tabla + índice HNSW (~`800 MB` para `100 000` vectores, sin incluir metadatos ni overhead de WAL).
- **Consumo RAM del contenedor:**
  - `C4-C R02` (`1 000 × 128`): `24.40 MiB / 768 MiB` (`3.18 %`).
  - `C4-C R03` (`2 500 × 128`): `29.92 MiB / 768 MiB` (`3.90 %`).
  - `C4-E` (`5 000 × 768`): pico **`29.55 MiB / 768 MiB` (`3.85 %`)**, `OOMKilled=false`. Host en `27 %–35 %` CPU y `56.4 %–57.5 %` RAM.

### 2.4 Incidencia `052954` y *CFS Throttling*
- **Incidencia `BENCH-005C4-C-20261221-052954.txt` (`REVIEW_REQUIRED`):** El script preventivo detuvo la ejecución al detectar `Container_CPU_Percent = 49.26 %` (`98.5 %` de la cuota de `0.5 CPU`), mientras el host permanecía holgado (`35 %` CPU, `48.38 %` RAM, `OOMKilled=false`).
- **Picos de latencia (`BENCH-005C4-E`):** Picos aislados de `45–51 ms` en consultas vectoriales confirman *CFS throttling* de Linux bajo la cuota de `0.5 CPU`.

---

## 3. Comparativa Operativa: HNSW vs. IVFFlat para AUREVION

| Criterio | **HNSW** (Recomendado por defecto — `ADR-005`) | **IVFFlat** (Alternativa para lotes estáticos) |
| :--- | :--- | :--- |
| **Inserciones incrementales** | Excelente: no requiere reentrenar el índice tras nuevas cargas. | Sensible: requiere `REINDEX` si cambia la distribución de clústeres. |
| **Tiempo de construcción (`5k × 768`)** | `2 011.2 ms` (~6.7× más lento que IVFFlat). | `299.9 ms` (muy rápido). |
| **Latencia consulta (`5k × 768`)** | `0.418 ms` media / `0.647 ms` P95 (`ef_search=80`). | `0.335 ms` media / `0.596 ms` P95 (`probes=5`). |
| **Recall observado** | `100 %` con `ef_search=80` (ajustable en tiempo de consulta). | `100 %` con `probes=5` (dependiente de `lists` y distribución). |
| **Uso recomendado en AUREVION** | Colecciones vivas (documentos, fragmentos, descripciones de entidades). | Índices analíticos reconstruidos por lotes nocturnos o snapshots estáticos. |

---

## 4. Umbral Funcional Aprobado de Recall (`ADR-010` / `Q-04`)

El propietario aprobó formalmente en [`DECISION-LOG.md`](../00-FOUNDATION/DECISION-LOG.md) el criterio de calidad vectorial:
- **Umbral aprobado:** `Recall@10` medio **≥ 95 %** y mínimo **≥ 90 %** (ajustando `hnsw.ef_search` entre `40` y `120`) medido sobre embeddings multilingües reales (`768` dim., `nomic-embed-text` o `multilingual-e5-base`), combinado con búsqueda textual (RRF) para mitigar falsos negativos de cualquier motor individual.
- **Pruebas pendientes antes de producción:** Escalar a `25 000–100 000` vectores de `768` dimensiones con filtros estructurados + permisos (`BENCH-010`) bajo la cuota de desarrollo aprobada de `1.0 CPU / 1.5 GiB RAM`.
