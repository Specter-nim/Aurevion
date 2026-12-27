# AUREVION — Análisis de Recursos, Líneas Base e Incidencias (Resource Analysis)

**Versión:** 1.0 (Consolidado y Corregido al 27/12/2026)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`HARDWARE-INVENTORY.md`](./HARDWARE-INVENTORY.md) | [`LOCAL-ENVIRONMENT.md`](./LOCAL-ENVIRONMENT.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md)

---

## 1. Política de Operación de Recursos (ADR-002)

| Banda de Utilización del Host | Acción Obligatoria |
| :--- | :--- |
| **0 % – 70 %** | Zona operativa normal (objetivo sostenido máximo ≤ 70 %). |
| **70 % – 74.9 %** | Zona de alerta: revisar tendencia, evitar lanzar cargas adicionales. |
| **≥ 75 %** | **Intervención preventiva:** reducir carga o detener la ejecución controlada. |

---

## 2. Líneas Base Medidas del Equipo Host

> **Regla metodológica:** Las dos líneas base corresponden a sesiones distintas y **no deben promediarse** como una sola captura.

| Métrica | Línea Base 1 (15 muestras / 2 s) | Línea Base 2 (15 muestras / 2 s) | Referencia Puntual Adicional |
| :--- | :--- | :--- | :--- |
| **CPU Promedio / Mín / Máx** | `34.87 %` (`27 %` – `46 %`) | `31.60 %` (`21 %` – `41 %`) | `40 %` |
| **Muestras ≥ 70 % / ≥ 75 %** | `0` / `0` | `0` / `0` | — |
| **RAM del Host** | — | `48.42 %` | `51.09 %` |
| **GPU / VRAM Usada** | — | `6 %` / `1 238 MiB` | `5 %` / `1 413 MiB` |
| **Temperatura / Potencia GPU** | — | `45.79 °C` / `29.74 W` | `46.67 °C` / `28.70 W` |

### Consumo del Host Durante Benchmarks Activos

| Benchmark | CPU Host | RAM Host | RAM Contenedor (`768 MiB` máx.) | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **BENCH-005C4-B** | `38 %` | `54.82 %–54.83 %` | `17.91 MiB` (`2.33 %`) | `COMPLETED` |
| **BENCH-005C4-C R01** | `32 %–54 %` (prom. `43.75 %`) | `49.39 %–49.98 %` | `15.4–23.35 MiB` (`2.01 %–3.04 %`) | `EXECUTION_COMPLETED` |
| **BENCH-005C4-C R02** | Dentro de umbral | Dentro de umbral | `24.40 MiB` (`3.18 %`) | `EXECUTION_COMPLETED` |
| **BENCH-005C4-C R03** | Dentro de umbral | Dentro de umbral | `29.92 MiB` (`3.90 %`) | `EXECUTION_COMPLETED` |
| **BENCH-005C4-E** | `27 %–35 %` | `56.4 %–57.5 %` | **`29.55 MiB` (`3.85 %`)** | `COMPLETED` |
| **BENCH-006A** | `18 %–57 %` | `59.9 %` | **`18.07 MiB` (`2.35 %`)** | `COMPLETED` |

**Conclusión empírica:** Con el equipo en uso habitual, la línea base ya ocupa ~`32–35 %` de CPU y ~`48–55 %` de RAM. El margen disponible hasta el límite del `70 %` es aproximadamente **~35 % de CPU** y **~15–20 % de RAM (~4.8–6.4 GiB)** mientras las aplicaciones de escritorio permanecen abiertas.

---

## 3. Auditoría de Procesos de Windows (Consumo de Fondo)

Se auditaron dos ventanas de ~10 segundos para identificar fuentes de carga competitiva en el equipo:

| Proceso | Instancias (Muestra 1 / 2) | CPU % (M1 / M2) | RAM MiB (M1 / M2) | Impacto en Pruebas |
| :--- | :--- | :--- | :--- | :--- |
| **`chrome`** | `17` / `16` | `2.23 %` / `0.35 %` | `1 929.98` / `1 926.28` | Mayor consumidor de RAM (~1.9 GiB). |
| **`steamwebhelper`** | `7` / `9` | `0.14 %` / `0.04 %` | `1 037.84` / `1 669.64` | Alto consumo de RAM (hasta ~1.67 GiB). |
| **`Discord`** | `6` / `6` | `1.50 %` / `0.72 %` | `1 165.47` / `1 141.77` | ~1.15 GiB RAM + CPU de fondo moderada. |
| **`Spotify`** | `7` / `7` | `0.80 %` / `0.64 %` | `1 097.94` / `1 099.39` | ~1.10 GiB RAM. |
| **`webwallpaper64`** | `12` / `12` | **`6.32 %` / `3.66 %`** | `1 013.14` / `1 012.26` | Mayor consumidor de CPU de fondo + ~1.0 GiB RAM. |
| **`NVIDIA Overlay` + `nvcontainer`** | `5+3` / `5+3` | Bajo (`0.05 %`) | `950.82` / `944.01` | ~0.95 GiB RAM combinados. |
| **`Docker Desktop` + `com.docker.backend`** | `3+2` (M2) | `0.07 %` | `519.88` | Overhead base del motor Docker en Windows. |

**Política:** No cerrar ni desinstalar aplicaciones automáticamente ni desactivar protecciones de seguridad. Para benchmarks de precisión futuros, documentar siempre si el equipo estaba en modo *uso habitual* o *estado controlado* (cierre manual por el propietario de apps no esenciales).

---

## 4. Análisis de Causa Raíz de Incidentes Registrados

| Incidencia | Archivo / Contexto | Causa Raíz Verificada | Mitigación Aplicada / Recomendada |
| :--- | :--- | :--- | :--- |
| **Corte preventivo `052954`** | `BENCH-005C4-C-20261221-052954.txt` (`REVIEW_REQUIRED`) | `Container_CPU_Percent = 49.26 %` (`98.5 %` de la cuota de `0.5 CPU`) disparó la guarda preventiva del script. El host estaba sano (`35 %` CPU, `48.38 %` RAM, `OOMKilled=false`). | Separar la guarda de saturación de cuota de contenedor de la guarda de saturación del host; perfil de desarrollo aprobado en `1.0 CPU / 1.5 GiB RAM` (`ADR-007`). |
| **Picos de `45–51 ms`** | `BENCH-005C4-E` y `BENCH-006A` (EN) | *CFS throttling* del kernel Linux al agotar el periodo de cuota de `0.5 CPU`. | Aumentar cuota de CPU del contenedor PostgreSQL para entornos integrados de desarrollo (ver [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md)). |
| **Docker no disponible** | `BENCH-005C2-20261220-120441.txt` (`REVIEW_REQUIRED`) | Pipe `//./pipe/dockerDesktopLinuxEngine` no disponible al arrancar el script. | Preflight obligatorio con verificación activa de `docker info` y `pg_isready` antes de toda carga. |
| **Error sintaxis SQL / PowerShell `else`** | Preflight inicial y post-`R03` | Escapado de comillas en `sh -c` (corregido vía stdin + `ON_ERROR_STOP=1`) y bloque interactivo `else` post-cierre en `R03` (sin impacto en datos ya cerrados). | Ejecutar siempre scripts parametrizados y validados desde archivo, no bloques interactivos ad-hoc. |

---

## 5. Recomendaciones de Presupuesto de Recursos

1. **PostgreSQL 17 es extremadamente eficiente en RAM** en estas escalas (`< 30 MiB` activos sobre `768 MiB` asignados), pero sensible a cuotas sub-unitarias de CPU (`0.5 CPU`) bajo construcción de índices o escrituras concurrentes.
2. **Margen disponible para el stack local de AUREVION (`ADR-007`):** Con `32 GB RAM` físicos y ~`15–17 GiB` usados por Windows + apps habituales, se aprobó evaluar WSL2 en `4 CPUs / 6 GB RAM` y PostgreSQL dev en `1.0 CPU / 1.5 GiB RAM`, manteniendo el consumo total del host por debajo del `70 %` (~`22.4 GB` RAM / ~`8.4` hilos equivalentes). El presupuesto detallado por contenedor se formaliza en [`05-OPERATIONS/RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md).
