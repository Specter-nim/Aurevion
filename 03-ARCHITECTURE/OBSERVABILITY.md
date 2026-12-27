> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura de Observabilidad (Observability)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`RESOURCE-ANALYSIS.md`](../02-BENCHMARKS/RESOURCE-ANALYSIS.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md) | [`NON-FUNCTIONAL-REQUIREMENTS.md`](../01-REQUIREMENTS/NON-FUNCTIONAL-REQUIREMENTS.md)

---

## 1. Enfoque: Observabilidad Ligera y Gratuita

Para respetar el presupuesto de recursos local (≤ 70 % host) y la política de herramientas gratuitas, el MVP evita desplegar stacks pesados de telemetría (como ELK completo) en la estación de trabajo local. Se diseña una observabilidad **estándar (OpenTelemetry-ready)** con baja huella de memoria.

---

## 2. Los Tres Pilares en AUREVION

### 2.1 Logs Estructurados (JSON)
- Todos los módulos emiten logs JSON hacia `stdout` con campos obligatorios: `timestamp_utc`, `level`, `service`, `module`, `correlation_id`, `user_id` (o `actor_id`), `agent_run_id` (si aplica), `duration_ms` y `status`.
- **Redacción obligatoria:** Filtro automático para impedir el volcado de contraseñas, tokens Bearer, claves API o contenido completo de documentos clasificados.

### 2.2 Métricas de Aplicación, Base de Datos y Recursos del Host
Exposición en formato estándar **Prometheus (`/metrics` interno en `127.0.0.1`)** y vistas nativas de PostgreSQL (`pg_stat_statements`, `pg_stat_activity`, `pg_stat_user_indexes`):

| Categoría | Métricas Clave | Propósito |
| :--- | :--- | :--- |
| **API / Búsqueda** | Latencia P50/P95/P99 por endpoint (`hybrid_search`, `traverse_graph`), tasa de errores 4xx/5xx | Verificar cumplimiento de `RNF-001` a `RNF-004`. |
| **PostgreSQL 17** | Conexiones activas, *cache hit ratio*, tiempo de ejecución de queries lentas (`> 100 ms`), tamaño de índices HNSW/GIN, estado de `autovacuum` | Detectar degradación temprana y necesidad de ajuste de índices. |
| **Agentes de IA** | Latencia por paso, herramientas invocadas, tasa de citas verificadas, tokens de entrada/salida y **coste acumulado diario/mensual** | Controlar calidad, alucinaciones y cumplir `RNF-018`. |
| **Host y Contenedores** | CPU host %, RAM host %, CPU contenedor vs. cuota (*CFS throttling* `nr_throttled`), RAM contenedor, espacio libre en `D:` y VRAM/temperatura GPU (si aplica) | Vigilar la banda 70 % / 75 % (`ADR-002`) y evitar recurrencia de picos de `45–51 ms`. |

### 2.3 Trazabilidad de Agentes y Consultas
- Cada solicitud HTTP genera un `correlation_id` propagado hasta las consultas SQL (como comentario SQL `/* req_id=... */`) y a cada fila de `ai.agent_steps` y `audit.audit_events`.
- Permite reconstruir en segundos por qué un agente dio una respuesta concreta, qué fragmentos leyó y cuánto costó la ejecución.

---

## 3. Reglas de Alerta Basadas en el Presupuesto de Recursos

| Condición de Alerta | Severidad | Acción Automática / Operativa |
| :--- | :--- | :--- |
| CPU o RAM del host > `70 %` sostenido (> 60 s) | `WARNING` | Registrar aviso; pausar nuevos trabajos en lote de ingestión/indexación. |
| CPU o RAM del host ≥ `75 %` | `CRITICAL` | Intervención preventiva: detener workers de fondo y alertar al operador (`ADR-002`). |
| Contenedor PostgreSQL > `85 %` de su cuota de RAM o CPU *throttling* sostenido | `WARNING` | Revisar `work_mem`, concurrencia o evaluar ajuste de cuota (`ADR-007`). |
| Espacio libre en `D:` < `50 GiB` (o `C:` < `30 GiB`) | `CRITICAL` | Bloquear nuevas cargas masivas y revisar rotación de respaldos. |
| Coste mensual de APIs de IA ≥ `80 %` / `100 %` del tope aprobado | `WARNING` / `CRITICAL` | Al `80 %` notificar; al `100 %` activar *circuit breaker* de API externa (`RNF-018`). |
