# AUREVION — Guía de Operación y Desarrollo Local Seguro (Local Development)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026 — Fase 1 habilitada)  
**Documentos relacionados:** [`LOCAL-ENVIRONMENT.md`](../02-BENCHMARKS/LOCAL-ENVIRONMENT.md) | [`RESOURCE-BUDGETS.md`](./RESOURCE-BUDGETS.md) | [`SECURITY-ARCHITECTURE.md`](../03-ARCHITECTURE/SECURITY-ARCHITECTURE.md)

---

## 1. Principios de Higiene del Entorno Local

1. **Preservación estricta de recursos históricos de Docker:**
   - El equipo aloja `20` imágenes, `34` contenedores y `10` volúmenes de proyectos previos (`BENCH-007`).
   - **Prohibido** ejecutar `docker system prune`, `docker volume prune` o borrar contenedores/imágenes que no lleven explícitamente el prefijo `aurevion-`.
2. **Ubicación exclusiva en unidad `D:`:**
   - Repositorio y artefactos de trabajo: `D:\Projects\AUREVION`
   - Evidencias de benchmarks: `D:\Aurevion-Benchmarks`
   - Respaldos: `D:\Development\Backups\AUREVION`
   - Discos virtuales Docker/WSL2 ya ubicados en `D:\Development\Docker\` y `D:\Development\WSL\`.
3. **Control manual de Git:** No ejecutar automatizaciones de `git commit` ni `git push` sin revisión y autorización expresa del propietario.
4. **Higiene de secretos:** Ninguna contraseña, token o clave API debe escribirse en archivos versionados ni en documentación. Usar `.env` local excluido por `.gitignore` y plantilla `.env.example` con marcadores vacíos.

---

## 2. Ciclo Diario de Trabajo Seguro (Una Vez Aprobado Gate 4)

### 2.1 Preflight antes de levantar servicios
- Confirmar que Docker Desktop está operativo (`docker info` responde sin error de pipe).
- Verificar espacio libre en `D:` (≥ `50 GiB` libres) y línea base de CPU/RAM del host (< `60 %` antes de levantar el stack).
- Confirmar que los puertos publicados en la configuración están estrictamente enlazados a `127.0.0.1`.

### 2.2 Operación durante el desarrollo
- Ejecutar únicamente los contenedores estrictamente necesarios para la tarea activa (ej. solo `aurevion-postgres` durante desarrollo de esquema/consultas).
- Vigilar la utilización del host: si CPU o RAM alcanza el **70 %**, pausar tareas de indexación o pruebas de carga; al **75 %**, detener el proceso de forma controlada.
- Mantener la prohibición de ejecutar scripts o comandos provenientes de salidas externas o documentos de prueba sin revisión humana previa.

### 2.3 Cierre limpio de sesión
- Detener los contenedores de AUREVION al finalizar la jornada (`Status=exited`, `ExitCode=0`, `OOMKilled=false`) para devolver el 100 % de CPU y RAM al equipo.
- Verificar periódicamente que ningún archivo temporal pesado haya quedado en `C:`.

---

## 3. Estrategia de Reproducibilidad Local

Cuando se apruebe Gate 4 y comience la Fase 1 de implementación:
- Fijar versiones exactas de imágenes Docker por tag y digest (ejemplo ya validado: `pgvector/pgvector:1.0.0-pg17-trixie`).
- Fijar dependencias de aplicación mediante archivos de bloqueo (*lockfiles*) y entornos virtuales aislados.
- Proveer scripts de carga de datos sintéticos reproducibles (*seed datasets* bilingües y grafos con ciclos) para ejecutar pruebas locales sin exponer datos empresariales reales sensibles.
