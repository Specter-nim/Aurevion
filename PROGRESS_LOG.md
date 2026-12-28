# AUREVION — Registro de Progreso de Documentación y Arquitectura

**Fecha de inicio:** 27 de diciembre de 2026  
**Modo de ejecución:** Sesión autónoma de arquitectura, ingeniería de datos y documentación técnica (cero código de producto, cero cambios en infraestructura/Docker/Git).  
**Fuentes de verdad auditadas:**
1. [`AUREVION_CONTEXTO_Y_BENCHMARKS_2026-12-23.md`](./AUREVION_CONTEXTO_Y_BENCHMARKS_2026-12-23.md)
2. [`AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md`](./AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md) *(prevalece sobre el documento del 23/12 en cualquier discrepancia)*
3. [`gu_a_de_arranque_y_pautas_para_antigravity_aurevion.md`](./gu_a_de_arranque_y_pautas_para_antigravity_aurevion.md) *(nota: corresponde a la guía de traspaso de Antigravity del 27/12/2026 presente en la raíz del proyecto)*

---

## Estado de Fases

| Fase | Carpeta / Alcance | Estado | Archivos Creados | Notas Clave |
| :--- | :--- | :--- | :--- | :--- |
| **Lectura** | Fuentes de verdad (3 archivos) | `COMPLETADA` | — | Regla de precedencia del Anexo 27/12 verificada. |
| **Fase 1** | `00-FOUNDATION/` | `COMPLETADA` | `PROJECT-CHARTER.md`, `VISION-AND-SCOPE.md`, `DECISION-LOG.md`, `OPEN-QUESTIONS.md` | Constitución del proyecto, alcance MVP vs. non-goals, ADRs iniciales y cuestionario priorizado. |
| **Fase 2** | `02-BENCHMARKS/` | `COMPLETADA` | `BENCHMARK-INDEX.md`, `HARDWARE-INVENTORY.md`, `LOCAL-ENVIRONMENT.md`, `POSTGRESQL-RESULTS.md`, `VECTOR-SEARCH-RESULTS.md`, `RESOURCE-ANALYSIS.md` | Consolidación íntegra con precedencia del Anexo 27/12, incidencias `REVIEW_REQUIRED` y análisis de CFS throttling. |
| **Fase 3** | `01-REQUIREMENTS/` | `COMPLETADA` | `ACTORS-AND-ROLES.md`, `FUNCTIONAL-REQUIREMENTS.md`, `NON-FUNCTIONAL-REQUIREMENTS.md`, `REQUIREMENTS-TRACEABILITY.md` | Modelo RBAC/ABAC, 25 RF, 18 RNF (local vs. híbrido) y matriz de trazabilidad contra benchmarks. |
| **Fase 4** | `04-DATA/` | `COMPLETADA` | `DOMAIN-MODEL.md`, `ENTITY-RELATIONSHIPS.md`, `SEARCH-STRATEGY.md`, `DATA-LIFECYCLE.md` | Ontología conceptual con ER Mermaid, esquema lógico PG17 + CYCLE, búsqueda híbrida RRF y ciclo de vida. |
| **Fase 5** | `03-ARCHITECTURE/` | `COMPLETADA` | `SYSTEM-OVERVIEW.md`, `LOGICAL-ARCHITECTURE.md`, `DATA-ARCHITECTURE.md`, `AI-ARCHITECTURE.md`, `SECURITY-ARCHITECTURE.md`, `DEPLOYMENT-ARCHITECTURE.md`, `OBSERVABILITY.md` | 7 borradores técnicos marcados explícitamente como pendientes de aprobación, con diagramas C4/secuencia/despliegue en Mermaid. |
| **Fase 6** | `05-OPERATIONS/` y `06-IMPLEMENTATION-PLAN/` | `COMPLETADA` | `RESOURCE-BUDGETS.md`, `BACKUP-AND-RECOVERY.md`, `LOCAL-DEVELOPMENT.md`, `HYBRID-DEPLOYMENT.md`, `PHASES.md`, `MILESTONES.md`, `ACCEPTANCE-CRITERIA.md` | Presupuestos local/WSL2, protocolo de restauración `BENCH-009`, estrategia híbrida y plan incremental con DoR/DoD. |
| **Auditoría** | Verificación integral | `COMPLETADA` | — | 33/33 archivos creados, 0 enlaces rotos, 0 archivos no-Markdown, 7/7 encabezados `BORRADOR TÉCNICO` verificados. |

---

## Bitácora Detallada

### Lectura y Fase 1 — `00-FOUNDATION/` (27/12/2026)
- Se leyeron íntegramente los 3 documentos fuente.
- Se crearon los 4 documentos fundacionales en `00-FOUNDATION/`:
  - [`00-FOUNDATION/PROJECT-CHARTER.md`](./00-FOUNDATION/PROJECT-CHARTER.md)
  - [`00-FOUNDATION/VISION-AND-SCOPE.md`](./00-FOUNDATION/VISION-AND-SCOPE.md)
  - [`00-FOUNDATION/DECISION-LOG.md`](./00-FOUNDATION/DECISION-LOG.md)
  - [`00-FOUNDATION/OPEN-QUESTIONS.md`](./00-FOUNDATION/OPEN-QUESTIONS.md)
- Se establecieron las compuertas de aprobación (Gates 1–4) y se marcaron explícitamente todas las decisiones abiertas como `[PENDIENTE DE APROBACIÓN]`.

### Fase 2 — `02-BENCHMARKS/` (27/12/2026)
- Se consolidaron todos los benchmarks ejecutados y auditados aplicando estrictamente las correcciones del Anexo 27/12/2026:
  - [`02-BENCHMARKS/BENCHMARK-INDEX.md`](./02-BENCHMARKS/BENCHMARK-INDEX.md)
  - [`02-BENCHMARKS/HARDWARE-INVENTORY.md`](./02-BENCHMARKS/HARDWARE-INVENTORY.md)
  - [`02-BENCHMARKS/LOCAL-ENVIRONMENT.md`](./02-BENCHMARKS/LOCAL-ENVIRONMENT.md)
  - [`02-BENCHMARKS/POSTGRESQL-RESULTS.md`](./02-BENCHMARKS/POSTGRESQL-RESULTS.md)
  - [`02-BENCHMARKS/VECTOR-SEARCH-RESULTS.md`](./02-BENCHMARKS/VECTOR-SEARCH-RESULTS.md)
  - [`02-BENCHMARKS/RESOURCE-ANALYSIS.md`](./02-BENCHMARKS/RESOURCE-ANALYSIS.md)
- Todas las incidencias (`052954`, `BENCH-005C2` 1.º intento) y el hallazgo transversal de *CFS throttling* (`45–51 ms`) quedaron documentados sin mezcla con resultados válidos.

### Fase 3 — `01-REQUIREMENTS/` (27/12/2026)
- Se diseñaron los requisitos del producto y su matriz de trazabilidad:
  - [`01-REQUIREMENTS/ACTORS-AND-ROLES.md`](./01-REQUIREMENTS/ACTORS-AND-ROLES.md)
  - [`01-REQUIREMENTS/FUNCTIONAL-REQUIREMENTS.md`](./01-REQUIREMENTS/FUNCTIONAL-REQUIREMENTS.md)
  - [`01-REQUIREMENTS/NON-FUNCTIONAL-REQUIREMENTS.md`](./01-REQUIREMENTS/NON-FUNCTIONAL-REQUIREMENTS.md)
  - [`01-REQUIREMENTS/REQUIREMENTS-TRACEABILITY.md`](./01-REQUIREMENTS/REQUIREMENTS-TRACEABILITY.md)
- Se diferenciaron métricas validadas en laboratorio local frente a objetivos de diseño híbrido/producción.

### Fase 4 — `04-DATA/` (27/12/2026)
- Se completó el diseño conceptual, lógico, de búsqueda híbrida y de ciclo de vida de datos:
  - [`04-DATA/DOMAIN-MODEL.md`](./04-DATA/DOMAIN-MODEL.md)
  - [`04-DATA/ENTITY-RELATIONSHIPS.md`](./04-DATA/ENTITY-RELATIONSHIPS.md)
  - [`04-DATA/SEARCH-STRATEGY.md`](./04-DATA/SEARCH-STRATEGY.md)
  - [`04-DATA/DATA-LIFECYCLE.md`](./04-DATA/DATA-LIFECYCLE.md)
- Se definieron umbrales cuantitativos explícitos que justifican permanecer en PostgreSQL 17 + `pgvector` y las condiciones bajo las cuales se evaluaría un motor especializado.

### Fase 5 — `03-ARCHITECTURE/` (27/12/2026)
- Se redactaron los 7 borradores técnicos de arquitectura (todos encabezados con el aviso de estado `BORRADOR TÉCNICO — Pendiente de aprobación antes de iniciar implementación.`):
  - [`03-ARCHITECTURE/SYSTEM-OVERVIEW.md`](./03-ARCHITECTURE/SYSTEM-OVERVIEW.md)
  - [`03-ARCHITECTURE/LOGICAL-ARCHITECTURE.md`](./03-ARCHITECTURE/LOGICAL-ARCHITECTURE.md)
  - [`03-ARCHITECTURE/DATA-ARCHITECTURE.md`](./03-ARCHITECTURE/DATA-ARCHITECTURE.md)
  - [`03-ARCHITECTURE/AI-ARCHITECTURE.md`](./03-ARCHITECTURE/AI-ARCHITECTURE.md)
  - [`03-ARCHITECTURE/SECURITY-ARCHITECTURE.md`](./03-ARCHITECTURE/SECURITY-ARCHITECTURE.md)
  - [`03-ARCHITECTURE/DEPLOYMENT-ARCHITECTURE.md`](./03-ARCHITECTURE/DEPLOYMENT-ARCHITECTURE.md)
  - [`03-ARCHITECTURE/OBSERVABILITY.md`](./03-ARCHITECTURE/OBSERVABILITY.md)

### Fase 6 — `05-OPERATIONS/` y `06-IMPLEMENTATION-PLAN/` (27/12/2026)
- Se completaron los 4 documentos operativos y los 3 documentos del plan de implementación:
  - [`05-OPERATIONS/RESOURCE-BUDGETS.md`](./05-OPERATIONS/RESOURCE-BUDGETS.md)
  - [`05-OPERATIONS/BACKUP-AND-RECOVERY.md`](./05-OPERATIONS/BACKUP-AND-RECOVERY.md)
  - [`05-OPERATIONS/LOCAL-DEVELOPMENT.md`](./05-OPERATIONS/LOCAL-DEVELOPMENT.md)
  - [`05-OPERATIONS/HYBRID-DEPLOYMENT.md`](./05-OPERATIONS/HYBRID-DEPLOYMENT.md)
  - [`06-IMPLEMENTATION-PLAN/PHASES.md`](./06-IMPLEMENTATION-PLAN/PHASES.md)
  - [`06-IMPLEMENTATION-PLAN/MILESTONES.md`](./06-IMPLEMENTATION-PLAN/MILESTONES.md)
  - [`06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md`](./06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md)

---

## Resumen Ejecutivo Final y Autoauditoría (27/12/2026)

### Resultado de Autoauditoría
- **Archivos planeados:** `33 / 33` creados (`0` faltantes) + `3` documentos fuente originales = `36` archivos Markdown totales.
- **Cumplimiento de reglas inquebrantables:**
  - `0` archivos de código fuente de producto, scaffolds, Dockerfiles o migraciones ejecutables (`NON_MD: 0`).
  - `0` comandos Docker ejecutados; `0` modificaciones en contenedores, imágenes, volúmenes históricos o configuración del SO.
  - `0` comandos Git ejecutados (`git init/add/commit/push`).
  - `0` enlaces internos rotos (`BROKEN_LINKS: 0`).
  - `7 / 7` archivos en `03-ARCHITECTURE/` encabezados con `> Estado: BORRADOR TÉCNICO — Pendiente de aprobación antes de iniciar implementación.`
  - Precedencia estricta aplicada del Anexo del 27/12/2026 en todas las cifras de hardware, Docker/WSL2, `pgbench`, JSONB/GIN, grafos `CYCLE`, FTS bilingüe, `pgvector` (128 y 768 dim.), incidencia `052954`, *CFS throttling* (`45–51 ms`) y estado de IA local (`BENCH-007`).

---

## Orden Recomendado de Revisión y Aprobación para el Propietario

Para cerrar la **Fase 0 (Gates 1–4)** y autorizar el paso a implementación sin retrabajo, revisa los documentos en este orden exacto:

1. **Gate 1 — Fundación y Evidencia Empírica:**
   - [`00-FOUNDATION/PROJECT-CHARTER.md`](./00-FOUNDATION/PROJECT-CHARTER.md)
   - [`00-FOUNDATION/VISION-AND-SCOPE.md`](./00-FOUNDATION/VISION-AND-SCOPE.md)
   - [`02-BENCHMARKS/BENCHMARK-INDEX.md`](./02-BENCHMARKS/BENCHMARK-INDEX.md) *(y sus 5 documentos detallados de respaldo)*
2. **Gate 2 — Requisitos y Trazabilidad:**
   - [`01-REQUIREMENTS/ACTORS-AND-ROLES.md`](./01-REQUIREMENTS/ACTORS-AND-ROLES.md)
   - [`01-REQUIREMENTS/FUNCTIONAL-REQUIREMENTS.md`](./01-REQUIREMENTS/FUNCTIONAL-REQUIREMENTS.md)
   - [`01-REQUIREMENTS/NON-FUNCTIONAL-REQUIREMENTS.md`](./01-REQUIREMENTS/NON-FUNCTIONAL-REQUIREMENTS.md)
   - [`01-REQUIREMENTS/REQUIREMENTS-TRACEABILITY.md`](./01-REQUIREMENTS/REQUIREMENTS-TRACEABILITY.md)
3. **Gate 3 — Datos y Borradores de Arquitectura:**
   - [`04-DATA/DOMAIN-MODEL.md`](./04-DATA/DOMAIN-MODEL.md), [`ENTITY-RELATIONSHIPS.md`](./04-DATA/ENTITY-RELATIONSHIPS.md), [`SEARCH-STRATEGY.md`](./04-DATA/SEARCH-STRATEGY.md), [`DATA-LIFECYCLE.md`](./04-DATA/DATA-LIFECYCLE.md)
   - [`03-ARCHITECTURE/SYSTEM-OVERVIEW.md`](./03-ARCHITECTURE/SYSTEM-OVERVIEW.md) → [`LOGICAL-ARCHITECTURE.md`](./03-ARCHITECTURE/LOGICAL-ARCHITECTURE.md) → [`DATA-ARCHITECTURE.md`](./03-ARCHITECTURE/DATA-ARCHITECTURE.md) → [`AI-ARCHITECTURE.md`](./03-ARCHITECTURE/AI-ARCHITECTURE.md) → [`SECURITY-ARCHITECTURE.md`](./03-ARCHITECTURE/SECURITY-ARCHITECTURE.md) → [`DEPLOYMENT-ARCHITECTURE.md`](./03-ARCHITECTURE/DEPLOYMENT-ARCHITECTURE.md) → [`OBSERVABILITY.md`](./03-ARCHITECTURE/OBSERVABILITY.md)
4. **Gate 4 — Operación y Plan de Implementación:**
   - [`05-OPERATIONS/RESOURCE-BUDGETS.md`](./05-OPERATIONS/RESOURCE-BUDGETS.md), [`BACKUP-AND-RECOVERY.md`](./05-OPERATIONS/BACKUP-AND-RECOVERY.md), [`LOCAL-DEVELOPMENT.md`](./05-OPERATIONS/LOCAL-DEVELOPMENT.md), [`HYBRID-DEPLOYMENT.md`](./05-OPERATIONS/HYBRID-DEPLOYMENT.md)
   - [`06-IMPLEMENTATION-PLAN/PHASES.md`](./06-IMPLEMENTATION-PLAN/PHASES.md), [`MILESTONES.md`](./06-IMPLEMENTATION-PLAN/MILESTONES.md), [`ACCEPTANCE-CRITERIA.md`](./06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md)
5. **Cierre de Decisiones Pendientes:**
   - Responder las 14 preguntas priorizadas (`Q-01` a `Q-14`, empezando por las 6 **CRÍTICAS**) en **[`00-FOUNDATION/OPEN-QUESTIONS.md`](./00-FOUNDATION/OPEN-QUESTIONS.md)** para consolidar los ADRs definitivos en [`00-FOUNDATION/DECISION-LOG.md`](./00-FOUNDATION/DECISION-LOG.md) y dar luz verde formal a la Fase 1.

---

## Sesión 2 — Cierre de Decisiones (`Q-01..Q-14`), Auditoría de Gates 1–4 y Arranque de Fase 1 (27/12/2026)

### 1. Errores e Inconsistencias Detectadas y Corregidas en la Auditoría Documental
1. **Marcador literal `$inspect` en `BENCH-006B`:** El anexo del 27/12 contenía `- **Cierre contenedor:** $inspect`; se documentó explícitamente en [`02-BENCHMARKS/POSTGRESQL-RESULTS.md`](./02-BENCHMARKS/POSTGRESQL-RESULTS.md) como `Status=exited`, `ExitCode=0`, `OOMKilled=false` con nota de auditoría.
2. **Desalineación de cuota de CPU/caché para desarrollo integrado (`Q-09` / `ADR-007`):** Los borradores iniciales (`DATA-ARCHITECTURE.md` y `RESOURCE-BUDGETS.md`) proponían `1.0–1.5 CPU` y `1024 MB`; se unificaron en todos los documentos a la decisión aprobada: **WSL2 `4 CPUs / 6 GB RAM`**, **PostgreSQL dev `1.0 CPU / 1.5 GiB RAM`** y **`effective_cache_size = 1GB`**.
3. **Alineación de nombres de tablas entre `04-DATA/` y `migrations/`:** Se sincronizó [`04-DATA/ENTITY-RELATIONSHIPS.md`](./04-DATA/ENTITY-RELATIONSHIPS.md) y [`03-ARCHITECTURE/AI-ARCHITECTURE.md`](./03-ARCHITECTURE/AI-ARCHITECTURE.md) con el esquema físico versionado de Fase 1 (`core.tenants`, `core.entities`, `core.entity_relationships`, `docs.documents`, `docs.document_embeddings`, `core.cases`, `core.case_entities`, `ai.agent_drafts`, `audit.audit_logs`).
4. **Cierre total de etiquetas pendientes y borradores:** Se cerraron las 14 preguntas en [`00-FOUNDATION/OPEN-QUESTIONS.md`](./00-FOUNDATION/OPEN-QUESTIONS.md), se promovieron los 19 ADRs (`ADR-001` a `ADR-019`) a estado `APROBADO` en [`00-FOUNDATION/DECISION-LOG.md`](./00-FOUNDATION/DECISION-LOG.md), se eliminaron **100 %** de las etiquetas `[PENDIENTE*]` (`PENDIENTE_TAGS: 0`) y se actualizaron los 7 documentos de `03-ARCHITECTURE/` al encabezado `> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026` (`BAD_ARCH_APPROVED_HEADERS: 0`, `BROKEN_LINKS: 0`).

### 2. Confirmación Formal de Cierre de Gates 1–4
| Gate | Alcance | Estado | Fecha |
| :--- | :--- | :---: | :--- |
| **Gate 1** | `00-FOUNDATION/` + `02-BENCHMARKS/` | `APROBADO` | 27/12/2026 |
| **Gate 2** | `01-REQUIREMENTS/` (`RF-001..025`, `RNF-001..018`, trazabilidad) | `APROBADO` | 27/12/2026 |
| **Gate 3** | `04-DATA/` + `03-ARCHITECTURE/` (v1.0) | `APROBADO` | 27/12/2026 |
| **Gate 4** | `05-OPERATIONS/` + `06-IMPLEMENTATION-PLAN/` | `APROBADO` | 27/12/2026 |

### 3. Inventario de Archivos Creados en Fase 1 y Validaciones Ejecutadas
- **Configuración e infraestructura dev aislada:**
  - [`.env.example`](./.env.example), [`.gitignore`](./.gitignore)
  - [`docker-compose.dev.yml`](./docker-compose.dev.yml) *(contenedor `aurevion-dev-postgres`, red `aurevion_dev_net`, volumen `aurevion_dev_pgdata`, bind `127.0.0.1:5433`, límites `1.0 CPU / 1536m`, `effective_cache_size=1GB`)*
- **Migración SQL inicial PostgreSQL 17 + `pgvector`:**
  - [`migrations/0001_initial_schema.sql`](./migrations/0001_initial_schema.sql) *(esquemas `core`, `docs`, `ai`, `audit`; `tenant_id` obligatorio en todas las tablas del dominio; `fts_es`/`fts_en` + GIN; `vector(768)` versionado + HNSW `m=16, ef_construction=64`; índices covering para `WITH RECURSIVE ... CYCLE`; trigger `append-only` en `audit.audit_logs`)*
- **Backend FastAPI (licencias permisivas MIT / Apache 2.0 / BSD):**
  - [`backend/pyproject.toml`](./backend/pyproject.toml)
  - [`backend/app/core/config.py`](./backend/app/core/config.py)
  - [`backend/app/core/database.py`](./backend/app/core/database.py)
  - [`backend/app/domain/models.py`](./backend/app/domain/models.py)
  - [`backend/app/api/health.py`](./backend/app/api/health.py)
  - [`backend/app/main.py`](./backend/app/main.py)
- **Frontend base (`pnpm` / Next.js / React / TypeScript):**
  - [`frontend/package.json`](./frontend/package.json), [`frontend/README.md`](./frontend/README.md)
- **Pruebas unitarias y estructurales (`tests/`):**
  - [`tests/test_config.py`](./tests/test_config.py), [`tests/test_domain_models.py`](./tests/test_domain_models.py), [`tests/test_health_api.py`](./tests/test_health_api.py), [`tests/test_sql_schema.py`](./tests/test_sql_schema.py)
- **Validaciones ejecutadas:**
  - `python -m compileall -q backend tests`: `OK` (exit code `0`)
  - Validación JSON `frontend/package.json`: `JSON_OK`
  - `python -m pytest -v tests`: **`9 passed in 0.96s`** (sin modificar Docker ni Git)

### 4. Comandos Manuales de PowerShell para Levantar Dev, Migrar y Probar Fase 1

Ejecuta estos comandos manualmente desde `D:\Projects\AUREVION` cuando desees iniciar el entorno de desarrollo local (asegurando previamente que Docker Desktop esté operativo):

```powershell
# 1. Crear archivo .env local a partir de la plantilla y definir una contraseña local segura
Copy-Item .env.example .env
# (Edita .env manualmente y sustituye CHANGE_ME_LOCAL_ONLY por tu contraseña local)

# 2. Verificar que Docker Desktop responde sin tocar contenedores históricos
docker info --format "CPUs={{.NCPU}} RAM={{.MemTotal}}"

# 3. Levantar únicamente el contenedor aislado de PostgreSQL 17 + pgvector de AUREVION
docker compose -f docker-compose.dev.yml --env-file .env up -d

# 4. Esperar a que PostgreSQL esté saludable y aplicar la migración inicial
docker exec -i aurevion-dev-postgres psql -U aurevion_dev -d aurevion_dev -v ON_ERROR_STOP=1 -f /migrations/0001_initial_schema.sql

# 5. Verificar tablas creadas y extensión pgvector
docker exec -i aurevion-dev-postgres psql -U aurevion_dev -d aurevion_dev -c "\dx" -c "\dt core.*|docs.*|ai.*|audit.*"

# 6. Ejecutar la suite de pruebas de Fase 1
$env:PYTHONPATH = "D:\Projects\AUREVION\backend"
python -m pytest -v tests

# 7. (Opcional) Levantar la API FastAPI en localhost (requiere asyncpg instalado en tu entorno Python)
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

# 8. Al terminar, detener limpiamente el contenedor sin borrar volúmenes
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 3 — Cierre de Fase 1: Persistencia `asyncpg`, Servicios Atómicos, API REST v1 y Suite de Pruebas (27/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Cierre de Fase 1
- **Core y configuración:**
  - [`backend/pyproject.toml`](./backend/pyproject.toml) *(dependencias 100 % MIT / Apache 2.0 / BSD: `fastapi`, `uvicorn`, `pydantic`, `asyncpg`, `pytest`, `httpx`)*
  - [`pytest.ini`](./pytest.ini) *(configuración de `pythonpath = backend` y marcador `integration`)*
  - [`backend/app/core/config.py`](./backend/app/core/config.py) *(pool `min_size=2`, `max_size=10`, CORS restringido a `localhost`/`127.0.0.1`, normalización `asyncpg_dsn`)*
  - [`backend/app/core/database.py`](./backend/app/core/database.py) *(pool `asyncpg` gestionado en `lifespan`, context managers `connection()` y `transaction()`)*
  - [`backend/app/core/errors.py`](./backend/app/core/errors.py) *(manejo centralizado HTTP 400, 403, 404, 409, 422, 500, 503 sin fuga de stacktraces ni SQL)*
  - [`backend/app/core/security.py`](./backend/app/core/security.py) *(validación estricta `X-Tenant-Id`, `X-Actor-Id`, `X-Actor-Role`, RBAC de escritura)*
- **Capa de persistencia parametrizada (`backend/app/repositories/`):**
  - [`audit_repository.py`](./backend/app/repositories/audit_repository.py)
  - [`entity_repository.py`](./backend/app/repositories/entity_repository.py) *(CRUD + filtros JSONB `@>` sobre índice GIN + borrado lógico)*
  - [`relationship_repository.py`](./backend/app/repositories/relationship_repository.py) *(validación de pertenencia al mismo `tenant_id`, filtros y revocación lógica)*
  - [`case_repository.py`](./backend/app/repositories/case_repository.py) *(CRUD + vinculación/desvinculación en `core.case_entities`)*
  - [`document_repository.py`](./backend/app/repositories/document_repository.py) *(ingesta SHA-256 + filtros FTS `fts_es`/`fts_en`)*
- **Schemas Pydantic v2 (`backend/app/schemas/`):**
  - [`common.py`](./backend/app/schemas/common.py), [`entities.py`](./backend/app/schemas/entities.py), [`relationships.py`](./backend/app/schemas/relationships.py), [`cases.py`](./backend/app/schemas/cases.py), [`documents.py`](./backend/app/schemas/documents.py), [`audit.py`](./backend/app/schemas/audit.py)
- **Servicios con transacciones atómicas y auditoría (`backend/app/services/`):**
  - [`entity_service.py`](./backend/app/services/entity_service.py), [`relationship_service.py`](./backend/app/services/relationship_service.py), [`case_service.py`](./backend/app/services/case_service.py), [`document_service.py`](./backend/app/services/document_service.py), [`audit_service.py`](./backend/app/services/audit_service.py)
- **API REST v1 y healthchecks (`backend/app/api/` y `main.py`):**
  - [`backend/app/api/health.py`](./backend/app/api/health.py) (`/health`, `/health/db`, `/api/v1/health`)
  - [`backend/app/api/v1/entities.py`](./backend/app/api/v1/entities.py), [`relationships.py`](./backend/app/api/v1/relationships.py), [`cases.py`](./backend/app/api/v1/cases.py), [`documents.py`](./backend/app/api/v1/documents.py), [`audit_logs.py`](./backend/app/api/v1/audit_logs.py), [`router.py`](./backend/app/api/v1/router.py)
  - [`backend/app/main.py`](./backend/app/main.py)
- **Pruebas automatizadas (`tests/`):**
  - [`tests/test_api_v1_unit.py`](./tests/test_api_v1_unit.py) *(pruebas unitarias de todos los endpoints v1, aislamiento por tenant, rechazo de auto-bucles/ventanas inválidas, RBAC y trazas de auditoría)*
  - [`tests/integration/test_postgres_phase1.py`](./tests/integration/test_postgres_phase1.py) *(integración real contra `aurevion-dev-postgres`, aislamiento entre 2 tenants y validación del trigger `append-only` en `audit.audit_logs`)*

### 2. Resultados Exactos de Validaciones Ejecutadas
- `python -m compileall -q backend tests` → **Exit code `0`** (`OK`)
- `python -m pytest -v tests` → **`12 passed, 1 skipped in 1.23s`** *(la prueba omitida corresponde a `@pytest.mark.integration` sin `AUREVION_RUN_INTEGRATION_TESTS=1`)*

### 3. Comandos Manuales de PowerShell (Integración Real y Arranque Local)

```powershell
# 1. Instalar asyncpg (Apache 2.0) si aún no está instalado en tu entorno Python
python -m pip install asyncpg

# 2. Asegurar que aurevion-dev-postgres esté levantado y saludable
docker compose -f docker-compose.dev.yml --env-file .env up -d
docker ps --filter "name=aurevion-dev-postgres"

# 3. Cargar variables de .env en la sesión actual de PowerShell
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

# 4. Ejecutar pruebas de integración reales contra aurevion-dev-postgres
$env:AUREVION_RUN_INTEGRATION_TESTS = "1"
python -m pytest -v -m integration tests

# 5. Levantar la API FastAPI en 127.0.0.1:8000 y verificar /health/db
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
# En otra terminal:
# Invoke-RestMethod http://127.0.0.1:8000/health/db

# 6. Al terminar, detener limpiamente el contenedor de desarrollo
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 4 — Fase 2: Grafos Recursivos (`CYCLE`), Embeddings Versionados y Búsqueda Híbrida (RRF) (27/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Fase 2
- **Higiene del repositorio:**
  - [`.gitignore`](./.gitignore) *(agregado `*.egg-info/`)*
- **Proveedor desacoplado de embeddings (`backend/app/providers/`):**
  - [`backend/app/providers/embeddings.py`](./backend/app/providers/embeddings.py) *(protocolo `EmbeddingProvider`, implementación determinista L2-normalizada `DeterministicHashEmbeddingProvider` de `768` dimensiones y helper `format_pgvector`)*
- **Schemas Pydantic v2 (`backend/app/schemas/`):**
  - [`graph.py`](./backend/app/schemas/graph.py) *(`max_depth` `1..4`, `max_nodes` `1..500`, `direction`, `rel_types`, `risk_levels`, `as_of`)*
  - [`embeddings.py`](./backend/app/schemas/embeddings.py) *(validación estricta `768` dimensiones, versionado `model_name`/`model_version`)*
  - [`search.py`](./backend/app/schemas/search.py) *(FTS, Semántica con `ef_search` `40..120` e Híbrida RRF con `rrf_k` configurable)*
- **Repositorios SQL parametrizados (`backend/app/repositories/`):**
  - [`graph_repository.py`](./backend/app/repositories/graph_repository.py) *(`WITH RECURSIVE ... CYCLE current_id SET is_cycle USING path`, `set_config('statement_timeout', '5000ms', true)`, aislamiento por `tenant_id` en cada salto)*
  - [`embedding_repository.py`](./backend/app/repositories/embedding_repository.py) *(upsert versionado en `docs.document_embeddings` con `$8::vector(768)`)*
  - [`search_repository.py`](./backend/app/repositories/search_repository.py) *(FTS bilingüe `websearch_to_tsquery` + `ts_rank_cd`; búsqueda semántica `pgvector` `<=>` con `set_config('hnsw.ef_search', ..., true)` y CTE HNSW-friendly)*
- **Servicios (`backend/app/services/`):**
  - [`graph_service.py`](./backend/app/services/graph_service.py), [`embedding_service.py`](./backend/app/services/embedding_service.py) *(con auditoría atómica en `audit.audit_logs`)*, [`search_service.py`](./backend/app/services/search_service.py) *(incluye función pura `fuse_rrf`)*
- **Endpoints API v1 y cableado (`backend/app/api/v1/` y `main.py`):**
  - [`graph.py`](./backend/app/api/v1/graph.py) (`POST /api/v1/graph/traverse`, `GET /api/v1/graph/entities/{entity_id}/neighborhood`)
  - [`documents.py`](./backend/app/api/v1/documents.py) (`POST/GET /api/v1/documents/{document_id}/embeddings`)
  - [`search.py`](./backend/app/api/v1/search.py) (`POST /api/v1/search/fts`, `/semantic`, `/hybrid`)
  - [`router.py`](./backend/app/api/v1/router.py) y [`backend/app/main.py`](./backend/app/main.py)
- **Pruebas automatizadas (`tests/`):**
  - [`tests/test_phase2_unit.py`](./tests/test_phase2_unit.py)
  - [`tests/integration/test_postgres_phase2.py`](./tests/integration/test_postgres_phase2.py) *(ciclo cerrado `A -> B -> C -> A`, aislamiento 2 tenants, FTS ES/EN, HNSW `ef_search=80` y RRF)*

### 2. Resultados de Validación Local
- `python -m compileall -q backend tests` → **Exit code `0`** (`OK`)
- `python -m pytest -v tests` → **`15 passed, 2 skipped in 1.39s`**

### 3. Comandos Manuales de PowerShell para Integración de Fase 2

```powershell
# 1. Asegurar aurevion-dev-postgres activo
docker compose -f docker-compose.dev.yml --env-file .env up -d

# 2. Cargar variables de .env en la sesión actual
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

# 3. Ejecutar pruebas de integración de Fase 1 + Fase 2 (grafos con ciclos + FTS + pgvector HNSW + RRF)
$env:AUREVION_RUN_INTEGRATION_TESTS = "1"
python -m pytest -v -m integration tests

# 4. Ejecutar toda la suite completa (unitarias + integración)
python -m pytest -v tests

# 5. Al finalizar, detener limpiamente el contenedor
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 5 — Fase 3: Agentes KYC Auditables, Guardrails Anti-Injection y Flujo HITL (27/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Fase 3
- **Configuración y RBAC de aprobación:**
  - [`.env.example`](./.env.example), [`backend/app/core/config.py`](./backend/app/core/config.py) *(`AUREVION_LLM_PROVIDER`, `AUREVION_OLLAMA_BASE_URL`, `AUREVION_OLLAMA_MODEL`, `AUREVION_AGENT_MAX_STEPS`)*
  - [`backend/app/core/security.py`](./backend/app/core/security.py) *(`APPROVAL_ROLES` = `system_admin`, `reviewer`; `require_approval_access`)*
- **Proveedores LLM desacoplados (`backend/app/providers/`):**
  - [`backend/app/providers/llm.py`](./backend/app/providers/llm.py) *(protocolo `LLMProvider`, `DeterministicKYCLLMProvider` offline \$0 y `OllamaLLMProvider` asíncrono sobre `httpx` apuntando a `http://127.0.0.1:11434` con timeout estricto y HTTP 503 si no está disponible)*
- **Guardrails y Orquestador KYC (`backend/app/agents/`):**
  - [`backend/app/agents/guardrails.py`](./backend/app/agents/guardrails.py) *(sanitización anti-prompt injection `<untrusted_evidence>`, allowlist estricta de herramientas de solo lectura, `StepBudget` ≤ 5 pasos y `enforce_privacy_policy` bloqueando proveedores externos ante documentos confidenciales/restringidos/PII)*
  - [`backend/app/agents/kyc_agent.py`](./backend/app/agents/kyc_agent.py) *(orquestador read-only por `tenant_id` usando `get_entity`, `traverse_graph`, `hybrid_search` y `get_case_context`)*
- **Persistencia HITL, Schemas y Servicios:**
  - [`backend/app/repositories/agent_draft_repository.py`](./backend/app/repositories/agent_draft_repository.py) *(compatible con `ai.agent_drafts` y estados `pending_approval` / `approved` / `rejected` de `0001_initial_schema.sql`)*
  - [`backend/app/schemas/agents.py`](./backend/app/schemas/agents.py)
  - [`backend/app/services/agent_draft_service.py`](./backend/app/services/agent_draft_service.py) *(transición atómica HITL con aplicación en `core.*`, bloqueo `409` en doble resolución y auditoría inmutable)*
  - [`backend/app/services/agent_service.py`](./backend/app/services/agent_service.py) *(auditoría atómica `agent.kyc_investigate` y `agent.privacy_block` en `audit.audit_logs`)*
- **API REST v1 y cableado:**
  - [`backend/app/api/v1/agents.py`](./backend/app/api/v1/agents.py) (`POST /api/v1/agents/kyc/investigate`, `GET /api/v1/agent-drafts`, `GET /api/v1/agent-drafts/{draft_id}`, `POST /api/v1/agent-drafts/{draft_id}/approve`, `POST /api/v1/agent-drafts/{draft_id}/reject`)
  - [`backend/app/api/v1/router.py`](./backend/app/api/v1/router.py) y [`backend/app/main.py`](./backend/app/main.py)
- **Pruebas automatizadas (`tests/`):**
  - [`tests/test_phase3_unit.py`](./tests/test_phase3_unit.py)
  - [`tests/integration/test_postgres_phase3.py`](./tests/integration/test_postgres_phase3.py)

### 2. Resultados de Validación Local
- `python -m compileall -q backend tests` → **Exit code `0`** (`OK`)
- `python -m pytest -v tests` → **`18 passed, 3 skipped in 2.61s`**

### 3. Comandos Manuales de PowerShell para Integración de Fase 3

```powershell
# 1. Asegurar aurevion-dev-postgres activo
docker compose -f docker-compose.dev.yml --env-file .env up -d

# 2. Cargar variables de .env en la sesión actual
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

# 3. Ejecutar pruebas de integración de Fase 1 + Fase 2 + Fase 3
$env:AUREVION_RUN_INTEGRATION_TESTS = "1"
python -m pytest -v -m integration tests

# 4. Ejecutar la suite completa (21 tests: unitarias + integración)
python -m pytest -v tests

# 5. Al finalizar, detener limpiamente el contenedor
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 6 — Fase 4: Frontend Analítico Next.js (`pnpm`), Despliegue Híbrido y Respaldos (27/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Fase 4
- **Frontend Next.js App Router + React + TypeScript (`frontend/`, licencias MIT):**
  - [`frontend/package.json`](./frontend/package.json), [`frontend/tsconfig.json`](./frontend/tsconfig.json), [`frontend/next.config.mjs`](./frontend/next.config.mjs) (`output: "standalone"`), [`frontend/.env.example`](./frontend/.env.example)
  - [`frontend/src/lib/types.ts`](./frontend/src/lib/types.ts) y [`frontend/src/lib/api.ts`](./frontend/src/lib/api.ts) *(cliente HTTP tipado cubriendo `/health/db` y todos los endpoints `/api/v1/*` con `ApiError` para 400/403/404/409/422/503)*
  - [`frontend/src/context/SessionContext.tsx`](./frontend/src/context/SessionContext.tsx) *(selector persistente de contexto local `X-Tenant-Id`, `X-Actor-Id`, `X-Actor-Role` y helpers RBAC `canWrite`/`canApprove`)*
  - [`frontend/src/components/AppShell.tsx`](./frontend/src/components/AppShell.tsx), [`frontend/src/app/globals.css`](./frontend/src/app/globals.css), [`frontend/src/app/layout.tsx`](./frontend/src/app/layout.tsx)
  - Vistas analíticas:
    - [`frontend/src/app/page.tsx`](./frontend/src/app/page.tsx) (Dashboard `/`: `/health/db`, KPIs y últimos eventos de auditoría)
    - [`frontend/src/app/entities/page.tsx`](./frontend/src/app/entities/page.tsx) (Entidades KYC y Relaciones)
    - [`frontend/src/app/cases/page.tsx`](./frontend/src/app/cases/page.tsx) (Casos KYC y vinculación de entidades)
    - [`frontend/src/app/graph/page.tsx`](./frontend/src/app/graph/page.tsx) (Explorador de Grafos `CYCLE` en SVG interactivo con alerta de ciclos y detalle de nodo)
    - [`frontend/src/app/search/page.tsx`](./frontend/src/app/search/page.tsx) (Ingesta documental + embeddings `768`d + búsqueda `FTS`, `Semantic` y `Hybrid RRF`)
    - [`frontend/src/app/agents/page.tsx`](./frontend/src/app/agents/page.tsx) (Lanzador de Agente KYC y bandeja HITL con Aprobar/Rechazar)
    - [`frontend/src/app/audit/page.tsx`](./frontend/src/app/audit/page.tsx) (Visor inmutable paginado de `audit.audit_logs`)
- **Despliegue Híbrido VPS Linux (`deploy/`):**
  - [`deploy/Dockerfile.backend`](./deploy/Dockerfile.backend) *(multi-stage Python 3.13 slim, usuario no-root `aurevion`, `HEALTHCHECK` HTTP)*
  - [`deploy/Dockerfile.frontend`](./deploy/Dockerfile.frontend) *(multi-stage Node 22 + `pnpm` standalone, usuario no-root `nextjs`)*
  - [`deploy/docker-compose.hybrid.yml`](./deploy/docker-compose.hybrid.yml) *(PostgreSQL 17 + `pgvector` con `wal_level=replica`, red interna aislada, límites explícitos CPU/RAM, solo proxy expuesto)*
  - [`deploy/.env.hybrid.example`](./deploy/.env.hybrid.example) y [`deploy/nginx.conf.example`](./deploy/nginx.conf.example)
- **Respaldos Locales y Pruebas Estructurales (`scripts/` y `tests/`):**
  - [`scripts/backup_postgres.ps1`](./scripts/backup_postgres.ps1) (`pg_dump -Fc` + `.sha256` en `D:\Development\Backups\Aurevion`)
  - [`scripts/verify_backup.ps1`](./scripts/verify_backup.ps1) (verificación de integridad `SHA-256`)
  - [`tests/test_phase4_deploy.py`](./tests/test_phase4_deploy.py)

### 2. Resultados Exactos de Validaciones Ejecutadas
- `pnpm install` (en `frontend/`): **OK** (`12.2s`, `next 15.5.31`, `react 19.3.1`, `typescript 5.9.3`)
- `pnpm typecheck` (`tsc --noEmit`): **Exit code `0`** (`0` errores)
- `pnpm build` (`next build` standalone): **Exit code `0`** (`✓ Compiled successfully in 6.3s`, `10/10` páginas estáticas generadas; rutas `/`, `/agents`, `/audit`, `/cases`, `/entities`, `/graph`, `/search`)
- `python -m compileall -q backend tests`: **Exit code `0`**
- `python -m pytest -v tests`: **`22 passed, 3 skipped in 1.92s`**

### 3. Comandos Manuales de PowerShell para Levantar el Stack Completo Local y Probar en Navegador

```powershell
# Terminal 1 — 1) Levantar PostgreSQL 17 + pgvector (aislado de AUREVION)
docker compose -f docker-compose.dev.yml --env-file .env up -d

# Obtener el UUID del tenant semilla ('default') para pegarlo en X-Tenant-Id del frontend
docker exec -i aurevion-dev-postgres psql -U aurevion_dev -d aurevion_dev -t -A -c "SELECT id FROM core.tenants WHERE slug = 'default';"

# Terminal 1 — 2) Cargar .env y arrancar el backend FastAPI en 127.0.0.1:8000
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

# Terminal 2 — 3) Arrancar el frontend Next.js en http://127.0.0.1:3000
Set-Location D:\Projects\AUREVION\frontend
Copy-Item .env.example .env.local -ErrorAction SilentlyContinue
pnpm dev

# Opcional — 4) Ejecutar respaldo local comprimido + verificación SHA-256
.\scripts\backup_postgres.ps1
# .\scripts\verify_backup.ps1 -DumpPath "D:\Development\Backups\Aurevion\<archivo>.dump"

# Al terminar — 5) Detener el contenedor dev limpiamente
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 7 — Fase 5: Endurecimiento Productivo, Autenticación JWT y Row-Level Security (RLS) (27/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Fase 5
- **Migración SQL idempotente (`migrations/`):**
  - [`migrations/0002_auth_and_rls.sql`](./migrations/0002_auth_and_rls.sql): tablas `core.users` y `core.refresh_tokens`, rol de mínimo privilegio `aurevion_app` (`NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS`, solo `SELECT, INSERT` en `audit.audit_logs`), y **`ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY`** en las 10 tablas con `tenant_id` (`core.entities`, `core.entity_relationships`, `core.cases`, `core.case_entities`, `docs.documents`, `docs.document_embeddings`, `ai.agent_drafts`, `audit.audit_logs`, `core.users`, `core.refresh_tokens`).
- **Autenticación JWT, RLS y Endurecimiento Backend (`backend/app/`):**
  - [`backend/pyproject.toml`](./backend/pyproject.toml) *(agregado `PyJWT>=2.9.0` MIT y `httpx>=0.27.0` BSD)*
  - [`.env.example`](./.env.example), [`deploy/.env.hybrid.example`](./deploy/.env.hybrid.example), [`backend/app/core/config.py`](./backend/app/core/config.py) *(validación estricta de `AUREVION_JWT_SECRET >= 32` chars y bloqueo de `AUREVION_ALLOW_DEV_HEADERS=true` en `production`)*
  - [`backend/app/core/auth.py`](./backend/app/core/auth.py) *(hashing `hashlib.scrypt` + `hmac.compare_digest`, JWT `HS256` estricto con rechazo de `alg: none`, `InMemoryRateLimiter` para HTTP 429)*
  - [`backend/app/core/errors.py`](./backend/app/core/errors.py) *(`UnauthorizedError` 401 y `TooManyRequestsError` 429)*
  - [`backend/app/core/security.py`](./backend/app/core/security.py) *(`Authorization: Bearer <token>` prioritario, fallback dev headers solo fuera de producción, `require_admin_access`)*
  - [`backend/app/core/database.py`](./backend/app/core/database.py) *(inyección automática `set_config('app.current_tenant_id', $1, true)` en `connection(tenant_id=...)` y `transaction(tenant_id=...)`, propagado a todos los servicios)*
  - [`backend/app/schemas/auth.py`](./backend/app/schemas/auth.py), [`backend/app/repositories/auth_repository.py`](./backend/app/repositories/auth_repository.py), [`backend/app/services/auth_service.py`](./backend/app/services/auth_service.py), [`backend/app/api/v1/auth.py`](./backend/app/api/v1/auth.py) (`/login`, `/refresh`, `/logout`, `/me`, `/users`)
  - [`backend/app/api/v1/router.py`](./backend/app/api/v1/router.py) y [`backend/app/main.py`](./backend/app/main.py) *(middleware de cabeceras de seguridad HTTP + límite de tamaño y profundidad JSON contra App-DoS)*
- **Frontend JWT (`frontend/`):**
  - [`frontend/src/lib/types.ts`](./frontend/src/lib/types.ts), [`frontend/src/lib/api.ts`](./frontend/src/lib/api.ts), [`frontend/src/context/SessionContext.tsx`](./frontend/src/context/SessionContext.tsx), [`frontend/src/components/AppShell.tsx`](./frontend/src/components/AppShell.tsx), [`frontend/src/app/login/page.tsx`](./frontend/src/app/login/page.tsx)
- **Higiene y Pruebas (`tests/` y `.gitignore`):**
  - [`.gitignore`](./.gitignore) *(agregado `*.tsbuildinfo`)*
  - [`tests/integration/_cleanup.py`](./tests/integration/_cleanup.py) *(limpieza completa de tenants temporales en `finally` para `test_postgres_phase1.py`, `phase2.py`, `phase3.py` y `phase5_rls.py`)*
  - [`tests/test_phase5_security.py`](./tests/test_phase5_security.py) y [`tests/integration/test_postgres_phase5_rls.py`](./tests/integration/test_postgres_phase5_rls.py)

### 2. Resultados Exactos de Validaciones Ejecutadas
- `python -m compileall -q backend tests` → **Exit code `0`**
- `python -m pytest -v tests` → **`26 passed, 4 skipped in 3.62s`**
- `pnpm typecheck` (`tsc --noEmit`) → **Exit code `0`** (`0` errores)
- `pnpm build` (`next build` standalone) → **Exit code `0`** (`✓ Compiled successfully in 5.8s`, `11/11` páginas estáticas incluyendo `/login`)

### 3. Comandos Manuales de PowerShell para Aplicar Migración `0002` y Correr Integración Completa (Fases 1–5)

```powershell
# 1. Asegurar aurevion-dev-postgres activo
docker compose -f docker-compose.dev.yml --env-file .env up -d

# 2. Aplicar la migración idempotente de Auth y Row-Level Security
docker exec -i aurevion-dev-postgres psql -U aurevion_dev -d aurevion_dev -v ON_ERROR_STOP=1 -f /migrations/0002_auth_and_rls.sql

# 3. Asegurar que .env define AUREVION_JWT_SECRET (>= 32 caracteres) y cargar variables en la sesión
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

# 4. Ejecutar TODA la suite (30 tests: 26 unitarias + 4 integración real Fases 1, 2, 3 y 5 RLS)
$env:AUREVION_RUN_INTEGRATION_TESTS = "1"
python -m pytest -v tests

# 5. Verificar que no quedaron tenants residuales de prueba en aurevion_dev
docker exec -i aurevion-dev-postgres psql -U aurevion_dev -d aurevion_dev -c "SELECT slug, name FROM core.tenants;"

# 6. Al terminar, detener limpiamente el contenedor
docker compose -f docker-compose.dev.yml down
```

---

## Sesión 8 — Fase 6: Certificación de Arquitectura, Empaquetado Híbrido y Validación RLS No-Superusuario (28/12/2026)

### 1. Hallazgos Críticos Auditados y Corregidos
1. **Separación `POSTGRES_USER` vs. `aurevion_app` (`NOBYPASSRLS`):** En `deploy/docker-compose.hybrid.yml` el usuario `POSTGRES_USER` coincidía con `AUREVION_DB_USER` (`aurevion_app`), lo cual lo habría creado como superusuario (evadiendo RLS). Se separaron estrictamente:
   - Bootstrap/migraciones: `POSTGRES_USER=${AUREVION_DB_ADMIN_USER:-aurevion_admin}` + `AUREVION_DB_ADMIN_PASSWORD`.
   - Aplicación backend: `AUREVION_DB_USER=aurevion_app` + `AUREVION_APP_DB_PASSWORD`.
   - Nuevo script idempotente [`deploy/init-app-role.sh`](./deploy/init-app-role.sh) (LF verificado) montado en `/docker-entrypoint-initdb.d/03_init_app_role.sh` tras `01_initial_schema.sql` y `02_auth_and_rls.sql`, asignando `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS PASSWORD :'app_password'` sin secretos hardcodeados.
2. **Sincronización de dependencias en `deploy/Dockerfile.backend`:** Se actualizó el stage `builder` para extraer e instalar las dependencias directamente desde `backend/pyproject.toml` usando `tomllib` (garantizando `PyJWT`, `asyncpg`, `httpx`, `fastapi`, `uvicorn`, `pydantic`) manteniendo usuario no-root `aurevion` y `HEALTHCHECK`.
3. **Variables de seguridad en `deploy/docker-compose.hybrid.yml` y bloqueo de placeholders en `config.py`:** Se añadieron `AUREVION_AUTH_MODE: jwt`, `AUREVION_ALLOW_DEV_HEADERS: "false"` y `AUREVION_JWT_SECRET: ${AUREVION_JWT_SECRET:?...}`. En [`backend/app/core/config.py`](./backend/app/core/config.py) se bloquean secretos placeholder (`REPLACE_WITH_`, `CHANGE_ME_`) cuando `AUREVION_ENV=production`.
4. **Alineación Nginx (`deploy/nginx.conf.example`):** `client_max_body_size 1m` alineado con `max_request_body_bytes` (1 MiB) del backend y `proxy_hide_header` en `/api/` y `/health` para evitar cabeceras de seguridad duplicadas.
5. **Verificación de `login`/`refresh`/`logout` bajo `FORCE ROW LEVEL SECURITY`:** Se confirmó que `AuthService` fija `set_config('app.current_tenant_id', str(tenant_id), true)` dentro de cada transacción antes de consultar `core.users` o `core.refresh_tokens`, permitiendo operar directamente como `aurevion_app` sin debilitar el aislamiento cross-tenant.
6. **Prueba E2E no-superusuario:** Se creó [`tests/integration/test_postgres_phase6_e2e.py`](./tests/integration/test_postgres_phase6_e2e.py) validando `pg_roles` (`rolsuper=false`, `rolbypassrls=false`), flujo completo E2E (`login` → `me` → entidades/ciclo/caso/documento/embedding 768d → `graph/traverse` → `search/hybrid` → `agents/kyc/investigate` → `approve` HITL → `audit-logs` → `refresh` → `logout` → rechazo post-logout), aislamiento de 2.º tenant y bloqueo de `UPDATE`/`DELETE` en `audit.audit_logs`.

### 2. Resultados Exactos de Validaciones Ejecutadas
- `deploy/init-app-role.sh` (verificación LF): **`LF_OK`**
- `docker compose -f deploy/docker-compose.hybrid.yml --env-file deploy/.env.hybrid.example config --quiet` → **`HYBRID_COMPOSE_EXIT=0`**
- `python -m compileall -q backend tests` → **Exit code `0`**
- `python -m pytest -v tests` → **`26 passed, 5 skipped in 6.19s`**
- `pnpm typecheck` (`tsc --noEmit`) → **Exit code `0`** (`0` errores)
- `pnpm build` (`next build` standalone) → **Exit code `0`** (`✓ Compiled successfully in 3.5s`, `11/11` páginas estáticas)
- **Estado Docker Desktop durante esta sesión:** Apagado (`open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`). No se crearon ni quedaron recursos temporales `aurevion_verify_*` activos; no se simuló ninguna salida Docker.
- **Documentación actualizada:** [`06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md`](./06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md) y [`06-IMPLEMENTATION-PLAN/MILESTONES.md`](./06-IMPLEMENTATION-PLAN/MILESTONES.md).

### 3. Comandos Exactos de PowerShell para Verificación Real en Docker (`aurevion_verify_`)

Una vez iniciado **Docker Desktop**, ejecuta este bloque desde `D:\Projects\AUREVION` (limpia automáticamente todos los recursos `aurevion_verify_*` en `finally` sin tocar `aurevion_dev_pgdata` ni contenedores históricos):

```powershell
$ErrorActionPreference = "Stop"
$adminPass = "VerifyAdminPass_2026_Temp!"
$appPass = "VerifyAppPass_2026_Temp!"
$jwtSecret = "verify-phase6-e2e-jwt-secret-key-with-32-plus-chars"

try {
    docker network create aurevion_verify_net | Out-Null

    docker run -d --name aurevion_verify_pg `
        --network aurevion_verify_net `
        --cpus 1.0 --memory 1536m --memory-swap 1536m `
        -p 127.0.0.1:5439:5432 `
        -e POSTGRES_DB=aurevion_verify `
        -e POSTGRES_USER=aurevion_admin `
        -e POSTGRES_PASSWORD=$adminPass `
        -e AUREVION_APP_DB_PASSWORD=$appPass `
        -v "${PWD}\migrations\0001_initial_schema.sql:/docker-entrypoint-initdb.d/01_initial_schema.sql:ro" `
        -v "${PWD}\migrations\0002_auth_and_rls.sql:/docker-entrypoint-initdb.d/02_auth_and_rls.sql:ro" `
        -v "${PWD}\deploy\init-app-role.sh:/docker-entrypoint-initdb.d/03_init_app_role.sh:ro" `
        pgvector/pgvector:1.0.0-pg17-trixie | Out-Null

    for ($i = 0; $i -lt 30; $i++) {
        docker exec aurevion_verify_pg pg_isready -U aurevion_admin -d aurevion_verify 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { break }
        Start-Sleep -Seconds 1
    }

    # Verificar idempotencia re-aplicando 0002_auth_and_rls.sql y revisar rol aurevion_app
    docker exec -i aurevion_verify_pg psql -U aurevion_admin -d aurevion_verify -v ON_ERROR_STOP=1 -f /docker-entrypoint-initdb.d/02_auth_and_rls.sql
    docker exec -i aurevion_verify_pg psql -U aurevion_admin -d aurevion_verify -c "SELECT rolname, rolsuper, rolbypassrls, rolcanlogin FROM pg_roles WHERE rolname IN ('aurevion_admin','aurevion_app');"

    # Ejecutar E2E real conectando directamente como aurevion_app (NOBYPASSRLS)
    $env:PYTHONPATH = "D:\Projects\AUREVION\backend"
    $env:AUREVION_VERIFY_ADMIN_DSN = "postgresql://aurevion_admin:$adminPass@127.0.0.1:5439/aurevion_verify"
    $env:AUREVION_VERIFY_APP_DSN = "postgresql://aurevion_app:$appPass@127.0.0.1:5439/aurevion_verify"
    $env:AUREVION_VERIFY_JWT_SECRET = $jwtSecret
    python -m pytest -v tests/integration/test_postgres_phase6_e2e.py

    # Validar builds multi-stage de backend y frontend
    docker build -f deploy/Dockerfile.backend -t aurevion-backend:verify .
    docker build -f deploy/Dockerfile.frontend -t aurevion-frontend:verify .
}
finally {
    docker rm -f aurevion_verify_pg 2>$null | Out-Null
    docker network rm aurevion_verify_net 2>$null | Out-Null
    docker rmi aurevion-backend:verify aurevion-frontend:verify 2>$null | Out-Null
    docker ps -a --filter "name=aurevion_verify_"
}
```

### 4. Siguientes Pasos Recomendados para el Propietario
1. Ejecutar el bloque anterior con Docker Desktop encendido para cerrar la certificación en vivo de `aurevion_app` + builds multi-stage.
2. Realizar commit manual de Fase 6 en Git cuando estés conforme.
3. *(Opcional)* Verificar/limpiar cualquier tenant residual previo en `aurevion_dev` (`SELECT slug, name FROM core.tenants;`).
4. Arrancar **`BENCH-008`** instalando **Ollama** sobre la `RTX 5070` (`12 227 MiB` total / ~`9 319 MiB` libres, respetando el techo ≤ `8 GiB` VRAM y política `70 % / 75 %` del host) para validar inferencia local con `OllamaLLMProvider`.

---

## Sesión 9 — Fase 7: Registro de `BENCH-008` e Integración Real de Ollama (`RTX 5070`) (28/12/2026)

### 1. Inventario de Archivos Creados / Actualizados en Fase 7
- **Documentación oficial de `BENCH-008` e hitos:**
  - [`02-BENCHMARKS/BENCH-008-OLLAMA-RTX5070.md`](./02-BENCHMARKS/BENCH-008-OLLAMA-RTX5070.md) *(Ollama `0.40.26` en RTX 5070: `nomic-embed-text` `768`d warm `18 ms`, `llama3.1:8b` warm `1 642 ms` / `111.45 tok/s`, carga simultánea `58.55 °C` y `7 355 / 12 227 MiB` = `60.1 %` VRAM)*
  - [`02-BENCHMARKS/BENCHMARK-INDEX.md`](./02-BENCHMARKS/BENCHMARK-INDEX.md), [`06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md`](./06-IMPLEMENTATION-PLAN/ACCEPTANCE-CRITERIA.md), [`06-IMPLEMENTATION-PLAN/MILESTONES.md`](./06-IMPLEMENTATION-PLAN/MILESTONES.md)
- **Proveedores locales Ollama y configuración (`backend/app/`):**
  - [`backend/app/providers/embeddings.py`](./backend/app/providers/embeddings.py) *(`OllamaEmbeddingProvider` asíncrono sobre `httpx` contra `/api/embed`, `is_local=True`, validación estricta `768` dims + normalización L2 y HTTP `503` limpio ante fallo/timeout)*
  - [`backend/app/providers/llm.py`](./backend/app/providers/llm.py) *(`OllamaLLMProvider` endurecido con `timeout_seconds=120.0`, `keep_alive="10m"`, extracción robusta de JSON limpio / envuelto en bloques markdown y fallback estructurado seguro)*
  - [`backend/app/core/config.py`](./backend/app/core/config.py), [`.env.example`](./.env.example), [`deploy/.env.hybrid.example`](./deploy/.env.hybrid.example) *(`AUREVION_EMBEDDING_PROVIDER`, `AUREVION_OLLAMA_EMBED_MODEL`, `AUREVION_OLLAMA_TIMEOUT_SECONDS=120.0`, `AUREVION_OLLAMA_KEEP_ALIVE=10m`)*
  - [`backend/app/agents/kyc_agent.py`](./backend/app/agents/kyc_agent.py), [`backend/app/services/agent_service.py`](./backend/app/services/agent_service.py) *(traza `is_local` en borrador y auditoría sin filtrar texto sensible)*
  - [`backend/app/main.py`](./backend/app/main.py) *(fábrica `_resolve_embedding_provider` y `_resolve_llm_provider`)*
- **Pruebas automatizadas (`tests/`):**
  - [`tests/test_phase7_ollama_unit.py`](./tests/test_phase7_ollama_unit.py) *(mocks `httpx` para embeddings/LLM + selección por `Settings`)*
  - [`tests/integration/test_ollama_live_phase7.py`](./tests/integration/test_ollama_live_phase7.py) *(integración real opt-in con `AUREVION_RUN_OLLAMA_TESTS=1` + `AUREVION_RUN_INTEGRATION_TESTS=1`)*

### 2. Resultados Exactos de Validaciones Ejecutadas
- `python -m compileall -q backend tests` → **Exit code `0`**
- `python -m pytest -v tests` → **`29 passed, 6 skipped in 2.56s`**

### 3. Comandos Manuales de PowerShell para Prueba en Vivo (`aurevion-dev-postgres` + Ollama RTX 5070)

```powershell
# 1. Asegurar aurevion-dev-postgres activo y Ollama escuchando en 127.0.0.1:11434
docker compose -f docker-compose.dev.yml --env-file .env up -d
Invoke-RestMethod http://127.0.0.1:11434/api/tags | Out-Null

# 2. Cargar variables de .env en la sesión actual
Get-Content .env | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

# 3. Ejecutar prueba de integración en vivo con nomic-embed-text (768d) + llama3.1:8b + pgvector + HITL
$env:PYTHONPATH = "D:\Projects\AUREVION\backend"
$env:AUREVION_RUN_INTEGRATION_TESTS = "1"
$env:AUREVION_RUN_OLLAMA_TESTS = "1"
python -m pytest -v tests/integration/test_ollama_live_phase7.py

# 4. (Opcional) Levantar la API local usando Ollama en vivo para probar desde http://127.0.0.1:3000
$env:AUREVION_EMBEDDING_PROVIDER = "ollama"
$env:AUREVION_LLM_PROVIDER = "ollama"
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000

# 5. Al terminar, detener limpiamente el contenedor dev
docker compose -f docker-compose.dev.yml down
```
