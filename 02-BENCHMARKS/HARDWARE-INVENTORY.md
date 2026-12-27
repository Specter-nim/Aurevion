# AUREVION — Inventario de Hardware Local (Hardware Inventory)

**Versión:** 1.0 (Corregido con Anexo 27/12/2026 y `BENCH-007`)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`LOCAL-ENVIRONMENT.md`](./LOCAL-ENVIRONMENT.md) | [`RESOURCE-ANALYSIS.md`](./RESOURCE-ANALYSIS.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md)

---

## 1. Ficha Técnica Verificada del Equipo Host

Todos los valores de esta tabla son **hechos medidos** obtenidos de las salidas del sistema y consolidados en el Anexo del 27/12/2026:

| Componente | Especificación Verificada | Notas Operativas |
| :--- | :--- | :--- |
| **Procesador (CPU)** | **Intel Core i5-12400** (6 núcleos físicos / 12 hilos, frecuencia base `2.50 GHz`) | Corregido en Anexo 27/12 (anteriormente no consignado en doc. 23/12). |
| **Placa Base** | **ASUS PRIME B660M-A WIFI D4** | Corregido en Anexo 27/12. |
| **Memoria RAM** | **32 GB DDR4-3200** | Uso habitual en reposo con apps de escritorio: ~`48 %–55 %` (~`15.5–17.4 GiB`). |
| **Tarjeta Gráfica (GPU)** | **NVIDIA GeForce RTX 5070 ASUS TUF** | VRAM reportada por `nvidia-smi`: `12 227 MiB` (`12 GB`). |
| **Driver / Límite GPU** | Driver NVIDIA **`621.47`**, límite de potencia **`250 W`** | Verificado en `BENCH-007` (27/12/2026). |
| **Fuente de Poder (PSU)** | **850 W**, certificación Platinum | Margen eléctrico amplio para picos de GPU/CPU. |
| **Refrigeración y Chasis** | DeepCool AIO de `360 mm` + ~`7` ventiladores | Soporte de suspensión S3 registrado. |

---

## 2. Almacenamiento Local

> **Nota metodológica:** Las mediciones de espacio libre corresponden a fechas distintas y **no deben mezclarse** como si fueran simultáneas. La medición más reciente es `BENCH-007` (27/12/2026).

| Unidad | Capacidad Total | Espacio Libre (`BENCH-007`, 27/12/2026) | Referencia Histórica (23/12/2026) | Rol en AUREVION |
| :--- | :--- | :--- | :--- | :--- |
| **C:** | `475.77 GiB` | **`100.78 GiB`** (~78.8 % usado) | `101.87 GiB` (`78.59 %` usado) | Sistema operativo Windows. **No ubicar datos ni volúmenes de AUREVION aquí.** |
| **D:** | `931.50 GiB` | **`399.90 GiB`** (~57.1 % usado) | `464.86 GiB` (`50.10 %` usado) | **Unidad principal** para proyecto, Docker VHDX, benchmarks y respaldos. |

### Rutas Clave en Unidad `D:`
- Proyecto documental y futuro repositorio: `D:\Projects\AUREVION`
- Evidencias de benchmarks: `D:\Aurevion-Benchmarks`
- Discos virtuales Docker Desktop: `D:\Development\Docker\DockerDesktopWSL\disk\`
- Swap WSL2: `D:\Development\WSL\swap.vhdx`
- Respaldo histórico VHDX Docker: `D:\Development\Backups\docker_data_backup.vhdx`

---

## 3. Perfil de Consumo de GPU en Reposo / Benchmarks de BD

| Muestra | Fecha / Contexto | Utilización GPU | VRAM Usada / Total | Temperatura | Potencia |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Muestra A** | Reposo / referencia (23/12) | `5 %` | `1 413 / 12 227 MiB` | `46.67 °C` | `28.70 W` |
| **Muestra B** | Reposo / referencia (23/12) | `6 %` | `1 238 / 12 227 MiB` | `45.79 °C` | `29.74 W` |
| **BENCH-005C4-B** | Inicio / fin prueba vectores exactos | `6 %` | `11.38 %` (~`1 391 MiB`) | `46.1–46.3 °C` | `28.72–31.45 W` |
| **BENCH-005C4-C R01** | Durante HNSW 500 vec. | `10–12 %` (prom. `11 %`) | `10.97–11.00 %` | `45.96–46.50 °C` | `31.51–39.00 W` |
| **BENCH-007** | Auditoría de infraestructura (27/12) | Reposo | `12 227 MiB` totales | **`45.67 °C`** | **`30.95 W`** |

**Interpretación:** La GPU permanece prácticamente inactiva durante todas las cargas de PostgreSQL y `pgvector` (como es esperable, ya que `pgvector` opera en CPU). Estos datos **no validan** capacidad de inferencia local de modelos de IA ni impacto térmico bajo carga sostenida de GPU.

---

## 4. Mediciones de Hardware Todavía Pendientes

- Temperaturas de CPU (`Intel Core i5-12400`) bajo carga sostenida de base de datos o inferencia.
- Benchmark controlado de IOPS / ancho de banda de almacenamiento en unidad `D:` (no crítico para MVP, útil antes de escalar >100k documentos).
- Perfil térmico, de potencia y consumo de VRAM de la `RTX 5070` bajo inferencia real (`BENCH-008`, solo si se aprueba inferencia local).
