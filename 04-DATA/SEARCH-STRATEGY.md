# AUREVION — Estrategia de Búsqueda Híbrida (Search Strategy)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 3 superado el 27/12/2026)  
**Documentos relacionados:** [`VECTOR-SEARCH-RESULTS.md`](../02-BENCHMARKS/VECTOR-SEARCH-RESULTS.md) | [`POSTGRESQL-RESULTS.md`](../02-BENCHMARKS/POSTGRESQL-RESULTS.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Arquitectura de Búsqueda Híbrida Unificada en PostgreSQL 17

En coherencia con `ADR-004` (arquitectura mínima sin motores externos), AUREVION combina tres señales complementarias dentro de PostgreSQL 17 + `pgvector`:

```mermaid
flowchart LR
    Q["Consulta del Usuario / Agente\n(Texto + Filtros + Contexto ABAC)"]
    Q --> FTS["Rama Léxica (FTS + GIN)\nes/en tsvector + ts_rank_cd\nTop-K1 candidatos"]
    Q --> VEC["Rama Semántica (pgvector HNSW)\nDistancia coseno 768 dim.\nTop-K2 candidatos"]
    Q --> FLT["Filtros Estructurados + ABAC\ntenant_id, clearance, fechas,\nJSONB/GIN, entity_type"]
    FLT --> FTS
    FLT --> VEC
    FTS --> RRF["Fusión de Ranking (RRF)\nscore = 1/(k+r_fts) + 1/(k+r_vec)"]
    VEC --> RRF
    RRF --> OUT["Top-N Unificado con Citas\ny Evidencia Trazable"]
```

---

## 2. Diseño de Cada Rama

### 2.1 Búsqueda Textual Bilingüe (FTS + GIN)
- **Configuraciones validadas:** `spanish` y `english` (`BENCH-005C3` y `BENCH-006A`).
- **Normalización:** Generación de `tsvector` ponderado (`A`: título/nombre canónico, `B`: resumen/etiquetas, `C`: cuerpo del fragmento) según el idioma detectado del documento.
- **Ranking:** `ts_rank_cd` combinado con filtros estructurados.
- **Extensión diferida a Fase 2 (`ADR-018` / `Q-13`):** La tolerancia a errores tipográficos (`pg_trgm`) y el diccionario de sinónimos de negocio quedan diferidos a Fase 2, previa ejecución de un benchmark dedicado de impacto en escritura/espacio.

### 2.2 Búsqueda Semántica Vectorial (`pgvector 1.0.0`)
- **Dimensionalidad base aprobada (`ADR-010` / `Q-05`):** **`768` dimensiones** (`vector(768)`) en la tabla versionada `docs.document_embeddings` (`model_name`, `model_version`), utilizando modelos multilingües open-source (`nomic-embed-text` o `multilingual-e5-base`), respaldada por `BENCH-005C4-E` (`40 MB` totales por cada `5 000` vectores + índice).
- **Índice por defecto (`ADR-005`):** **HNSW** (`m = 16, ef_construction = 64`, `vector_cosine_ops`), con `hnsw.ef_search` ajustable entre **`40` y `120`** (`80` estándar de alta precisión — `100 %` recall en `BENCH-005C4-E` con `0.647 ms` P95).
- **Índice alternativo:** **IVFFlat** reservado exclusivamente para tablas/snapshots estáticos reconstruidos por lotes donde prime el build rápido (`0.30 s` vs. `2.01 s` en `5k × 768`).
- **Umbral de calidad aprobado (`ADR-010` / `Q-04`):** **`Recall@10` ≥ 95 % medio y ≥ 90 % mínimo** medido sobre embeddings reales del piloto KYC/Compliance.
- **Interacción con filtros ABAC:** Cuando los filtros estructurados son altamente selectivos (<5 % de la tabla), PostgreSQL puede experimentar sub-resultados con ANN puro; se debe configurar **escaneo iterativo de `pgvector`** (disponible en versiones modernas de `pgvector`) o sobre-muestreo controlado (`K2 = 3 × N` a `5 × N`) antes de la fusión.

### 2.3 Fusión de Ranking: Reciprocal Rank Fusion (RRF)
Para combinar resultados léxicos y semánticos sin depender de escalas de puntuación incompatibles (`ts_rank_cd` vs. similitud coseno), se utiliza **RRF**:

$$\text{Score}_{\text{RRF}}(d) = w_{\text{fts}} \cdot \frac{1}{k + \text{rank}_{\text{fts}}(d)} + w_{\text{vec}} \cdot \frac{1}{k + \text{rank}_{\text{vec}}(d)}$$

- Constante estándar inicial: $k = 60$, pesos balanceados $w_{\text{fts}} = 0.5, w_{\text{vec}} = 0.5$ (ajustables por tipo de consulta: mayor peso léxico para códigos/identificadores exactos, mayor peso semántico para preguntas conceptuales).
- **Ventaja operativa:** Ejecutable directamente en un único query SQL con CTEs (`fts_candidates`, `vec_candidates`, `fused`) dentro de PostgreSQL 17, reduciendo viajes de red y manteniendo consistencia transaccional y de permisos.

---

## 3. Umbrales Objetivos para Evaluar Motores Especializados (Cuándo Salir de PostgreSQL)

Siguiendo la regla de **arquitectura mínima basada en evidencia**, **NO** se introducirá Elasticsearch/OpenSearch, Neo4j ni Qdrant/Milvus mientras PostgreSQL 17 cumpla los `RNF`. Solo se abrirá un ADR de extracción si pruebas reales demuestran de forma sostenida alguno de los siguientes umbrales:

| Capacidad | Mantener en PostgreSQL 17 + `pgvector` | Umbral de Evaluación de Motor Dedicado |
| :--- | :--- | :--- |
| **Búsqueda Vectorial** | Hasta ~`500 000 – 1 000 000` fragmentos (`768` dim., ~`4–8 GB` índice HNSW) con P95 ≤ `200 ms` y recall ≥ `95 %`. | > `1–2 millones` de vectores activos con filtros ABAC complejos donde la RAM de índices HNSW sature el servidor o P95 supere `200 ms` pese a particionamiento/cuantización (`halfvec`). |
| **Búsqueda Textual** | Hasta ~`500 000` documentos con FTS bilingüe, `pg_trgm` y facetas básicas (P95 ≤ `150 ms`). | Necesidad demostrada de agregaciones/facetas masivas en tiempo real, resaltado complejo multilenguaje (>5 idiomas) o > `1 millón` de documentos con alta tasa de indexación concurrente. |
| **Grafos** | Recorridos locales de 1–4 saltos, detección de ciclos (`CYCLE`) y filtros de negocio hasta ~`500 000 – 1 000 000` aristas. | Consultas globales de analítica de grafos (PageRank, detección de comunidades a gran escala, recorridos ≥ 6 saltos sin filtros en grafos hiperdensos de millones de aristas). |
