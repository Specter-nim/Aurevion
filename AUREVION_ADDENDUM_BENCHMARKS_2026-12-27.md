# AUREVION — Anexo de Consolidación y Correcciones de Benchmarks

**Fecha:** 27 de diciembre de 2026
**Documento base:** `AUREVION_CONTEXTO_Y_BENCHMARKS_2026-12-23.md`
**Estado:** Benchmarks de base de datos consolidados; listo para estructuración documental y cierre de arquitectura.

## 1. Correcciones verificadas al documento maestro

- **Hardware (Sección 4):** CPU `Intel Core i5-12400` (6 núcleos / 12 hilos, 2.50 GHz base); placa base `ASUS PRIME B660M-A WIFI D4`.
- **Docker VHDX (Secciones 5.2 y 6.2):** Los discos virtuales activos ya operan en `D:\Development\Docker\DockerDesktopWSL\disk\docker_data.vhdx` (13.67 GiB) y `ext4.vhdx` (0.14 GiB).
- **BENCH-005B V2 (Sección 10.2):** Ejecutado con límite de tasa (`rate limit schedule lag: avg 0.420 ms`, ~5 TPS), lo que explica 942 tx en 180 s.
- **BENCH-005C1 (Sección 11.2):** Selectividad real de `100` registros de alto riesgo sobre `10 000` (1 %), coherente con `Rows Removed by Filter: 9900`.
- **BENCH-005C2 V2 (Sección 12.3):** Total de `121` nodos incluyendo la raíz (`120` descendientes alcanzables en profundidades 1–4).
- **Incidencia 052954 (Sección 16):** Causada por `Container_CPU_Percent = 49.26 %` (98.5 % de la cuota de 0.5 CPU) con el host en 35 % CPU y 48.38 % RAM.
- **Recursos R02 y R03 (Sección 17):** En `R02` la RAM del contenedor llegó a `24.40 MiB / 768 MiB` (`3.18 %`); en `R03` a `29.92 MiB / 768 MiB` (`3.90 %`).
- **Alineación PostgreSQL:** En pruebas posteriores se ajustó `effective_cache_size = '512MB'` para reflejar el límite real de `768 MiB` del contenedor.

## 2. Nuevos benchmarks completados

### BENCH-005C4-D (2 500 vectores × 128 dim., 25 clústeres)
- **Exacta:** `0.369 ms` media / `0.553 ms` P95 / `100 %` recall.
- **HNSW (`m=16, ef_construction=64`, build `576.9 ms`, índice `2040 kB`):** `ef_search=40` → `0.074 ms` media / `0.119 ms` P95 / `99.90 %` recall medio (`90 %` mín.); `ef_search=80/120` → `100 %` recall.
- **IVFFlat (`lists=50`, build `18.0 ms`, índice `1520 kB`):** `probes=5/10/20` → `0.026–0.058 ms` media / `0.043–0.095 ms` P95 / `100 %` recall.

### BENCH-005C4-E (5 000 vectores × 768 dim., 50 clústeres)
- **Dataset:** Tabla `20 MB`; cada índice ocupa `20 MB` (`40 MB` totales).
- **Exacta:** `23.344 ms` media / `60.952 ms` P95 / `100 %` recall.
- **HNSW (build `2011.2 ms`):** `ef_search=80` → `0.418 ms` media / `0.647 ms` P95 / `100 %` recall.
- **IVFFlat (`lists=70`, build `299.9 ms`):** `probes=5` → `0.335 ms` media / `0.596 ms` P95 / `100 %` recall.
- **Recursos:** Host `27 %–35 %` CPU, `56.4 %–57.5 %` RAM; contenedor pico `29.55 MiB / 768 MiB` (`3.85 %`), `OOMKilled=false`.
- **Hallazgo operativo:** Picos aislados de `45–51 ms` confirman *CFS throttling* por la cuota de `0.5 CPU`.

### BENCH-006A (Grafos con ciclos + FTS combinado)
- **Grafo (10 000 entidades / 25 000 aristas, `3560 kB`):** 4 saltos con cláusula `CYCLE` → `0.993 ms` media / `1.391 ms` P95 (`229.6` nodos prom.); filtrado por relación y riesgo → `0.075 ms` media / `0.232 ms` P95.
- **Búsqueda textual combinada (20 000 docs bilingües, `9752 kB`, GIN `1368 kB`):** Español `0.380 ms` media / `0.705 ms` P95; Inglés `1.270 ms` media / `0.501 ms` P95 (`ts_rank_cd` + filtros estructurados).
- **Recursos:** Host `18 %–57 %` CPU, `59.9 %` RAM; contenedor pico `18.07 MiB / 768 MiB` (`2.35 %`).

## 3. Reglas activas para el inicio en Antigravity

1. Respetar todas las reglas de la Sección 26 del documento maestro.
2. No iniciar código de producto sin aprobar previamente la arquitectura y la trazabilidad de requisitos.
3. Mantener límites de recursos (70 % objetivo sostenido / 75 % intervención preventiva), ejecución local primero, herramientas gratuitas/escalables y sin borrar volúmenes o contenedores Docker históricos.
4. No ejecutar commits ni pushes de Git de forma automática.

### BENCH-006B (Concurrencia pgbench, 15 s por caso, sin rate limit)
- **RW_c4_j2:** tps = 890.826619 (without initial connection time) | latency average = 4.490 ms
- **RO_c4_j2:** tps = 18114.571049 (without initial connection time) | latency average = 0.221 ms
- **RW_c8_j2:** tps = 811.791025 (without initial connection time) | latency average = 9.855 ms
- **Cierre contenedor:** $inspect

### BENCH-007 (Auditoría de infraestructura e IA local — 27/12/2026)
- **GPU:** NVIDIA GeForce RTX 5070 (driver 621.47, 12 227 MiB VRAM, 250 W límite, 45.67 °C / 30.95 W en reposo).
- **Almacenamiento:** D: 399.9 GiB libres de 931.5 GiB; C: 100.78 GiB libres de 475.77 GiB.
- **Docker (solo lectura):** 20 imágenes (10.49 GB), 34 contenedores, 10 volúmenes locales (433.4 MB), caché 545.7 MB.
- **Runtimes IA local:** Python 3.13.5, PyTorch 2.9.0+cpu (CUDA: False), Ollama no instalado. La evaluación de inferencia local en GPU queda pendiente de instalación CUDA/Ollama si la arquitectura híbrida decide usar inferencia local.
