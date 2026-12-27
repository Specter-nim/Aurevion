# AUREVION — Presupuestos de Recursos Locales (Resource Budgets)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026)  
**Documentos relacionados:** [`HARDWARE-INVENTORY.md`](../02-BENCHMARKS/HARDWARE-INVENTORY.md) | [`RESOURCE-ANALYSIS.md`](../02-BENCHMARKS/RESOURCE-ANALYSIS.md) | [`DATA-ARCHITECTURE.md`](../03-ARCHITECTURE/DATA-ARCHITECTURE.md)

---

## 1. Capacidad Física y Techo Operativo del Host (`ADR-002`)

| Recurso | Capacidad Física Verificada | Línea Base Habitual (Windows + Apps) | Techo Sostenido (70 %) | Corte Preventivo (75 %) | Margen Disponible para AUREVION |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CPU** | `Intel Core i5-12400` (`6C / 12T`, `2.50 GHz` base) | ~`31.6 % – 34.9 %` (~`4` hilos eq.) | `70 %` (~`8.4` hilos eq.) | `75 %` (~`9.0` hilos eq.) | **~`35 %` CPU (~`3.5–4.0` hilos eq.)** |
| **RAM** | `32 GB DDR4-3200` | ~`48.4 % – 55.0 %` (~`15.5–17.6 GiB`) | `70 %` (`22.4 GiB`) | `75 %` (`24.0 GiB`) | **~`4.8 – 6.9 GiB` RAM** |
| **VRAM GPU** | `RTX 5070` (`12 227 MiB`, límite `250 W`) | ~`1 238 – 1 413 MiB` (`10–11.5 %`), `~30 W` | `70 %` (`~8 560 MiB`) | `75 %` (`~9 170 MiB`) | **~`7 100 MiB` VRAM** *(solo si se aprueba `BENCH-008`)* |
| **Disco `D:`** | `931.50 GiB` | `531.6 GiB` usados (`399.9 GiB` libres) | Mantener ≥ `100 GiB` libres | Alerta crítica < `50 GiB` libres | **~`250 – 300 GiB` seguros en `D:`** |
| **Disco `C:`** | `475.77 GiB` | `100.78 GiB` libres (`~78.8 %` usado) | **0 GiB para AUREVION** | Alerta crítica < `30 GiB` libres | **`0 GiB` (prohibido usar `C:`)** |

---

## 2. Presupuesto Aprobado para WSL2 y Contenedores Docker (`ADR-007` / `Q-09`)

Actualmente WSL2/Docker Desktop expone **`2 CPUs` y `~4.1 GB RAM`** (con `1.0 GiB` swap en `D:\Development\WSL\swap.vhdx`).

### Escenario A — Sin modificar WSL2 (Base actual: `2 CPUs / 4.1 GB RAM`)
Viable únicamente para **PostgreSQL aislado + pruebas unitarias ligeras**, pero insuficiente para ejecutar simultáneamente PostgreSQL (`1.0 CPU`) + Backend API + Frontend Web sin recurrir a *CFS throttling* (`45–51 ms` medidos en `BENCH-005C4-E`).

### Escenario B — Aprobado para Evaluación Controlada en Desarrollo Integrado (`ADR-007` / `Q-09`)
Configuración objetivo de `.wslconfig` para desarrollo integrado: **`4 CPUs` y `6 GB RAM`** (dejando `8` hilos y `26 GB` de margen en Windows):

| Componente / Contenedor | Cuota CPU | Límite RAM | Swap Adicional | Justificación Empírica |
| :--- | :---: | :---: | :---: | :--- |
| **`aurevion-dev-postgres` (PG17 + `pgvector`)** | **`1.0 CPU`** | **`1.5 GiB`** | `0` | Mitiga *CFS throttling* (`45–51 ms`) y saturación de escrituras de `0.5 CPU` (`BENCH-006B`). Permite `effective_cache_size = 1GB` y `shared_buffers = 384MB`. |
| **`aurevion-api` (FastAPI + Worker)** | `1.0 CPU` | `1.5 GiB` | `0` | Holgura para API, chunking y orquestación de agentes sin afectar al host. |
| **`aurevion-web` (Next.js / React)** | `0.5 CPU` | `768 MiB` | `0` | Servidor ligero de interfaz analítica. |
| **Margen del kernel WSL2 / Docker** | `1.5 CPU` | `~2.2 GiB` | `1.0 GiB` (`D:`) | Evita OOM a nivel VM WSL2. |
| **Total Máximo Stack AUREVION** | **`≤ 4.0 CPUs` (33 % del host)** | **`≤ 6.0 GiB` (18.8 % del host)** | — | **Sumado a la línea base (35 % CPU / 50 % RAM), mantiene el host en ~68 % pico ≤ 70 % objetivo.** |

---

## 3. Reglas de Operación de GPU Local (`RTX 5070`)

- **Estado actual:** Inactiva para AUREVION (`PyTorch 2.9.0+cpu`, `Ollama` no instalado según `BENCH-007`).
- **Presupuesto futuro (condicionado a aprobación `Q-06` y éxito de `BENCH-008`):**
  - Techo máximo asignable a modelos locales: **`≤ 8.0 GiB VRAM`** (sumado a ~`1.3 GiB` de Windows/Overlay mantiene total ~`9.3 GiB`, evaluando límite térmico < `75 °C` y potencia controlada dentro de `250 W`).
  - Prohibido ejecutar simultáneamente indexación pesada masiva en CPU + inferencia pesada en GPU sin validar que el host no cruce el `75 %`.
