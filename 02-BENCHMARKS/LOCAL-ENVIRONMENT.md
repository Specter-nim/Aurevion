# AUREVION — Entorno Local de Ejecución (Local Environment)

**Versión:** 1.0 (Corregido con Anexo 27/12/2026 y `BENCH-007`)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`HARDWARE-INVENTORY.md`](./HARDWARE-INVENTORY.md) | [`RESOURCE-ANALYSIS.md`](./RESOURCE-ANALYSIS.md) | [`LOCAL-DEVELOPMENT.md`](../05-OPERATIONS/LOCAL-DEVELOPMENT.md)

---

## 1. Arquitectura del Entorno Local Observado

```mermaid
flowchart TB
    WIN["Windows Host\ni5-12400 (6C/12T) | 32 GB RAM | RTX 5070"]
    WSL["WSL2 (Ubuntu / Docker Backend)\nExpone: 2 CPUs | ~4.1 GB RAM (3.8 GiB Ubuntu) | 1.0 GiB Swap"]
    DD["Docker Desktop 4.45.0 / Engine 28.3.3\nAPI 1.51 | Contexto: desktop-linux | linux/amd64"]
    VHDX["Discos Virtuales Activos en D:\nD:\\Development\\Docker\\DockerDesktopWSL\\disk\\\ndocker_data.vhdx (13.67 GiB) | ext4.vhdx (0.14 GiB)"]
    CONT["Contenedor aurevion-bench-pgvector\npgvector:1.0.0-pg17-trixie\nLímites: 0.5 CPU | 768 MiB RAM | 0 Swap adicional"]

    WIN --> WSL --> DD --> CONT
    DD --> VHDX
```

---

## 2. Configuración Verificada de WSL2 y Docker Desktop

| Capa | Parámetro | Valor Medido / Confirmado |
| :--- | :--- | :--- |
| **WSL2 (Ubuntu)** | Procesadores lógicos (`nproc`) | `2` |
| **WSL2 (Ubuntu)** | Memoria visible (`free -h`) | `3.8 GiB` total (`1.0 GiB` swap en `D:\Development\WSL\swap.vhdx`) |
| **Docker Desktop** | Versión Desktop / Engine / API | `4.45.0` / `28.3.3` / `1.51` |
| **Docker Engine** | Recursos expuestos (`docker info`) | `CPUs = 2`, `RAM_bytes = 4 108 050 432` (`~4.1 GB`) |
| **Almacenamiento Docker** | `docker_data.vhdx` activo | `D:\Development\Docker\DockerDesktopWSL\disk\docker_data.vhdx` (`13.67 GiB`) |
| **Almacenamiento Docker** | `ext4.vhdx` activo | `D:\Development\Docker\DockerDesktopWSL\disk\ext4.vhdx` (`0.14 GiB`) |
| **Respaldo Histórico** | Copia verificada SHA-256 (`True`) | `D:\Development\Backups\docker_data_backup.vhdx` (`~12.36 GiB`, origen previo en `C:`) |

> **Observación crítica:** Los `2 CPUs` y `~4.1 GB RAM` expuestos por Docker/WSL2 son un límite de configuración de la máquina virtual WSL2, **no** la capacidad física del equipo (`6C/12T`, `32 GB RAM`).

---

## 3. Contenedor de Pruebas y PostgreSQL 17 + `pgvector`

| Parámetro | Valor Verificado |
| :--- | :--- |
| **Contenedor principal** | `aurevion-bench-pgvector` (previo inicial: `aurevion-bench-postgres` con `postgres:17`) |
| **Imagen** | `pgvector/pgvector:1.0.0-pg17-trixie` (`linux/amd64`) |
| **Digest SHA-256** | `sha256:5b07d56d9dff59b4dcfa6bb385f1870c9c4a2f30389bab4444e8d361e0739061` |
| **Motor de BD** | `PostgreSQL 17.12` (`Debian 17.12-1.pgdg13+1`, `x86_64`) |
| **Extensión vectorial** | `vector 1.0.0` (métodos verificados en `pg_am`: `HNSW` e `IVFFlat`) |
| **Límite de CPU** | `0.5 CPU` (`500 000 000` nanocpus) |
| **Límite de RAM / Swap** | `768 MiB` (`805 306 368` bytes) / `MemorySwap = 805 306 368` (sin swap adicional) |
| **Base de datos / Usuario** | `aurevion_vector_bench` / `aurevion` |

### Parámetros de PostgreSQL (Preflight vs. Ajustes de Pruebas)

| Parámetro | Valor Preflight Inicial | Ajuste en Pruebas Posteriores (Anexo 27/12) | Notas |
| :--- | :--- | :--- | :--- |
| `shared_buffers` | `128 MiB` (`16 384 × 8 kB`) | `128 MiB` | Adecuado para contenedor de `768 MiB`. |
| `effective_cache_size` | `4 GiB` *(desalineado inicialmente)* | **`512 MB`** *(corregido)* | Alineado al límite real de `768 MiB` del contenedor. |
| `work_mem` | `4 MiB` | `4 MB` (sesión) | Conservador para evitar OOM en concurrencia. |
| `maintenance_work_mem` | `64 MiB` | `32 MB` (sesión en benchmarks vectoriales) | Controla pico de RAM al construir HNSW/IVFFlat. |
| `max_connections` | `20` | `20` | Suficiente para pruebas locales. |
| `max_parallel_workers*` | `0` | `0` (`jit = off`, `statement_timeout = '60s'`) | Evita competencia de CPU bajo cuota de `0.5 CPU`. |

---

## 4. Inventario Docker de Solo Lectura (`BENCH-007`, 27/12/2026)

| Recurso Docker | Cantidad / Tamaño Registrado | Política de Gobierno |
| :--- | :--- | :--- |
| **Imágenes** | `20` imágenes (`10.49 GB`) | **Solo lectura.** No borrar imágenes históricas de otros proyectos. |
| **Contenedores** | `34` contenedores (mayoría detenidos) | Los contenedores de AUREVION se detienen al finalizar (`ExitCode=0`). |
| **Volúmenes locales** | `10` volúmenes (`433.4 MB`) | **Prohibido ejecutar `docker system prune -a --volumes`.** |
| **Build Cache** | `545.7 MB` | Mantener sin limpieza destructiva hasta inventario formal. |

---

## 5. Estado de Runtimes de IA Local (`BENCH-007`, 27/12/2026)

| Componente | Estado Medido | Implicación Arquitectónica |
| :--- | :--- | :--- |
| **Python** | `3.13.5` instalado | Disponible para tooling/backend local si se aprueba `ADR-009`. |
| **PyTorch** | `2.9.0+cpu` (**`CUDA: False`**) | **No** hay aceleración GPU activa en Python actualmente. |
| **Ollama** | **No instalado** | No hay servidor local de inferencia LLM/embeddings operativo hoy. |

**Conclusión:** La inferencia local en la `RTX 5070` es una **capacidad futura opcional** que requiere instalación controlada de CUDA/Ollama y ejecución de `BENCH-008` antes de depender de ella en arquitectura.

---

## 6. Política de Seguridad y Privacidad Local

- **Equipo privado:** No se abren puertos de administración a Internet ni servidores MCP sin autenticación.
- **Control manual de ejecución:** Los scripts y comandos se revisan antes de ejecutarse; sin agentes persistentes con privilegios no auditados (se verificó ausencia de proceso `codex` activo).
- **Barreras del sistema operativo:** No modificar registro de Windows, firewall, antivirus ni políticas de seguridad para inflar benchmarks.
- **Protocolo de contenedor:** Verificar `docker info` antes de iniciar (incidencia previa `//./pipe/dockerDesktopLinuxEngine` resuelta con espera controlada) y detener el contenedor al terminar verificando `ExitCode=0` y `OOMKilled=false`.
