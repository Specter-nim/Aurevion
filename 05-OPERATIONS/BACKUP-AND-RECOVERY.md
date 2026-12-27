# AUREVION — Estrategia de Respaldo y Recuperación (Backup & Recovery)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026)  
**Documentos relacionados:** [`LOCAL-ENVIRONMENT.md`](../02-BENCHMARKS/LOCAL-ENVIRONMENT.md) | [`DATA-LIFECYCLE.md`](../04-DATA/DATA-LIFECYCLE.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Estado Actual de Respaldos (Hechos Verificados)

- Existe una copia histórica del disco virtual Docker en `D:\Development\Backups\docker_data_backup.vhdx` (`~12.36 GiB`) con verificación criptográfica `SHA-256` (`True`) respecto al origen previo en `C:`.
- **Brecha reconocida:** Verificar el hash de una copia **no sustituye una prueba de restauración**. La validación real de restauración está registrada como prueba pendiente **`BENCH-009`**.
- Los discos activos actuales residen en `D:\Development\Docker\DockerDesktopWSL\disk\docker_data.vhdx` (`13.67 GiB`).

---

## 2. Objetivos RPO y RTO Aprobados (`ADR-017` / `Q-12`)

| Entorno | RPO (Pérdida Máxima) | RTO (Recuperación Máxima) | Mecanismo Principal |
| :--- | :--- | :--- | :--- |
| **Local (MVP / Desarrollo)** | ≤ `24 horas` | ≤ `1 hora` | `pg_dump` en formato custom comprimido (`-Fc`) + respaldo incremental de binarios en `D:\Development\Backups\AUREVION\` + manifiesto `SHA-256`. |
| **Híbrido / Producción (V2)** | ≤ `15 minutos` | ≤ `30 minutos` | Respaldo físico base (`pg_basebackup`) + archivado continuo de WAL (*Point-in-Time Recovery — PITR*) + replicación de bucket S3 en región/destino separado. |

---

## 3. Estrategia Multicapa en Entorno Local

1. **Nivel 1 — Respaldo Lógico de Base de Datos (`pg_dump`):**
   - Preferido sobre la copia del archivo `.vhdx` completo porque genera archivos pequeños (decenas/cientos de MB en lugar de `13.67 GiB`), es consistente en caliente y portable entre versiones/servidores.
   - Incluye explícitamente todos los esquemas (`core`, `docs`, `sec`, `ai`, `audit`) y metadatos de extensión `pgvector`.
   - Rotación sugerida: últimos `7` diarios + `4` semanales en `D:\Development\Backups\AUREVION\db\`.
2. **Nivel 2 — Binarios Ingeridos y Configuración:**
   - Respaldo sincronizado de la carpeta de documentos originales en `D:` (excluyendo secretos en claro sin cifrar; los archivos `.env` se respaldan en gestor de contraseñas personal del propietario).
3. **Nivel 3 — Snapshot de Infraestructura (`docker_data.vhdx`):**
   - Solo antes de cambios mayores de Docker Desktop/WSL2, con Docker completamente detenido (`wsl --shutdown`), verificando espacio libre en `D:` y hash `SHA-256`.

---

## 4. Protocolo Obligatorio de Prueba de Restauración (`BENCH-009`)

Ningún respaldo se considera operativo hasta superar el siguiente protocolo periódico (obligatorio antes de cerrar Fase 1 y mensualmente en operación):

1. **Verificación de integridad:** Recalcular `SHA-256` del archivo de respaldo contra su manifiesto.
2. **Entorno descartable aislado:** Levantar un contenedor PostgreSQL 17 + `pgvector` temporal e independiente (sin tocar el contenedor principal ni volúmenes históricos).
3. **Restauración (`pg_restore`):** Restaurar el respaldo completo y verificar `ExitCode = 0`.
4. **Validación funcional post-restauración:**
   - Conteo de filas en `core.entities`, `core.relations`, `docs.document_chunks` y `audit.audit_events`.
   - Ejecución de 1 consulta FTS bilingüe, 1 recorrido `WITH RECURSIVE ... CYCLE` y 1 consulta HNSW `pgvector` verificando resultados idénticos.
5. **Limpieza controlada:** Detener y eliminar únicamente el contenedor descartable de prueba de restauración y registrar el informe con tiempo total (RTO medido).
