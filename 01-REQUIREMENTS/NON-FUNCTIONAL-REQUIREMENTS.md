# AUREVION — Requisitos No Funcionales (Non-Functional Requirements)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 2 superado el 27/12/2026)  
**Documentos relacionados:** [`FUNCTIONAL-REQUIREMENTS.md`](./FUNCTIONAL-REQUIREMENTS.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md) | [`OBSERVABILITY.md`](../03-ARCHITECTURE/OBSERVABILITY.md)

> **Regla de rigor:** Las metas de **Entorno Local** se fundamentan en los benchmarks locales medidos (`02-BENCHMARKS/`). Las metas de **Entorno Híbrido / Producción** son **objetivos de diseño (hipótesis técnicas)** que deberán validarse mediante pruebas de carga reales antes del paso a producción.

---

## 1. Rendimiento y Latencia (`RNF-PERF`)

| ID | Dimensión | Objetivo Entorno Local (MVP) | Objetivo Entorno Híbrido / Producción *(Hipótesis)* | Base Empírica Local |
| :--- | :--- | :--- | :--- | :--- |
| **RNF-001** | Búsqueda textual bilingüe (FTS + filtros) | P95 **≤ 50 ms** (escala ≤ 50k docs) | P95 **≤ 150 ms** (escala ≤ 500k docs) | `BENCH-006A`: `0.705 ms` (ES) / `0.501 ms` (EN) P95 en `20k` docs (`0.5 CPU`). |
| **RNF-002** | Búsqueda vectorial `pgvector` (768 dim.) | P95 **≤ 100 ms** (escala ≤ 50k vec.) | P95 **≤ 200 ms** (escala ≤ 500k vec.) | `BENCH-005C4-E`: `0.647 ms` P95 HNSW (`5k × 768`, `0.5 CPU`, picos CFS `45–51 ms`). |
| **RNF-003** | Búsqueda híbrida completa (FTS + Vector + RRF + ABAC) | P95 **≤ 250 ms** extremo a extremo API | P95 **≤ 500 ms** extremo a extremo API | Compuesto de `006A` + `005C4-E` + overhead API (pendiente `BENCH-010`). |
| **RNF-004** | Recorrido de grafo hasta 4 saltos (`CYCLE`) | P95 **≤ 100 ms** (≤ 50k aristas, con *fan-out cap*) | P95 **≤ 300 ms** (≤ 500k aristas, con filtros) | `BENCH-006A`: `1.391 ms` P95 (sin filtro) / `0.232 ms` P95 (filtrado) en `25k` aristas. |
| **RNF-005** | Calidad de recuperación vectorial (`Recall@10`) | **≥ 95 %** medio / **≥ 90 %** mínimo (`ADR-010`, `ef_search` `40–120`) | **≥ 95 %** medio / **≥ 90 %** mínimo | `BENCH-005C4-E`: `100 %` recall en 50 clústeres (`ef_search=80`). |
| **RNF-006** | Concurrencia transaccional | Soporte estable de **1–5 usuarios concurrentes** en local | **20–50 usuarios concurrentes** en instancia híbrida inicial | `BENCH-006B`: `18 114 TPS` RO, `890 TPS` RW en 4 clientes (`0.5 CPU`, satura en 8 clientes RW). |

---

## 2. Presupuesto de Recursos y Estabilidad (`RNF-RES`)

| ID | Requisito No Funcional | Criterio de Cumplimiento |
| :--- | :--- | :--- |
| **RNF-007** | **Política de utilización del host local (ADR-002):** La ejecución combinada del stack local de AUREVION junto con Windows no debe superar **70 % de utilización sostenida** de CPU o RAM, activando reducción de carga o corte preventivo al **75 %**. | Telemetría en scripts y monitoreo local confirma 0 violaciones sostenidas > 70 %. |
| **RNF-008** | **Aislamiento de cuotas por contenedor:** Todo contenedor de AUREVION debe desplegarse con límites explícitos de CPU y memoria, con `effective_cache_size` alineado a la RAM real del contenedor y `OOMKilled=false`. | Inspección de contenedores confirma límites explícitos y ausencia de OOM. |
| **RNF-009** | **Disciplina de almacenamiento:** 100 % de los volúmenes de datos, índices y respaldos locales deben ubicarse en la unidad `D:` (`399.9 GiB` libres), manteniendo `C:` sin crecimiento por AUREVION. | Auditoría de rutas y espacio libre en `C:` y `D:`. |

---

## 3. Seguridad, Privacidad y Cumplimiento (`RNF-SEC`)

| ID | Requisito No Funcional | Criterio de Cumplimiento |
| :--- | :--- | :--- |
| **RNF-010** | **Aislamiento de red local:** Los servicios locales solo escuchan en `127.0.0.1` (`localhost`); prohibido exponer puertos a Internet o interfaces públicas sin TLS + autenticación fuerte. | Verificación de bindings de red en configuración de despliegue. |
| **RNF-011** | **Protección contra Prompt Injection:** Los documentos ingeridos se tratan estrictamente como **datos no confiables**, nunca como instrucciones ejecutables para el agente ni para el sistema operativo. | Pruebas adversarias de inyección indirecta en documentos no logran ejecutar herramientas fuera de permiso ni exfiltrar datos. |
| **RNF-012** | **Gestión de secretos:** Cero contraseñas, API keys o tokens en código fuente, documentación o imágenes Docker. Uso obligatorio de variables de entorno locales excluidas de Git o gestor de secretos en híbrido. | Escaneo automático de secretos previo a cada fase. |
| **RNF-013** | **Cifrado y privacidad (`ADR-014`):** Datos clasificados como confidenciales empresariales / PII restringido. Procesamiento local por defecto; prohibido enviar fragmentos sensibles a APIs externas sin anonimización o aprobación explícita. TLS 1.3 en tránsito en despliegues híbridos y cifrado en reposo a nivel de volumen. | Validación de políticas de privacidad, bloqueo de envío externo no autorizado, TLS y volumen cifrado. |
| **RNF-014** | **Inmutabilidad de auditoría:** Los registros de auditoría y trazas de agentes son `append-only` para la aplicación; el usuario de aplicación no posee privilegios `UPDATE` ni `DELETE` sobre tablas de auditoría. | Verificación de permisos `GRANT`/`REVOKE` en PostgreSQL. |

---

## 4. Observabilidad, Respaldo y Mantenibilidad (`RNF-OPS`)

| ID | Requisito No Funcional | Criterio de Cumplimiento |
| :--- | :--- | :--- |
| **RNF-015** | **Logs estructurados y trazabilidad:** Todos los componentes emiten logs en formato JSON estructurado con `correlation_id`, `user_id` y `agent_run_id`, sin volcar secretos ni payloads sensibles en claro. | Revisión de logs en pruebas de integración. |
| **RNF-016** | **Respaldo verificable y recuperación (`ADR-017`):** Local = respaldo diario `pg_dump` comprimido + verificación `SHA-256` en `D:` (RPO ≤ `24 h`, RTO ≤ `1 h`) y prueba periódica de restauración (`BENCH-009`). Híbrido = PITR con WAL (RPO ≤ `15 min`). | Ejecución exitosa de restauración en base de datos aislada de verificación. |
| **RNF-017** | **Portabilidad y cero *vendor lock-in*:** La plataforma debe poder desplegarse en local (Docker) o en cualquier servidor/nube compatible con PostgreSQL 17 y contenedores OCI estándar. | Despliegue reproducible sin dependencias propietarias de un único proveedor cloud. |
| **RNF-018** | **Control de costes de IA:** Toda invocación a APIs externas de LLM/embeddings (si se aprueban en `Q-06`) debe contabilizar tokens y coste estimado por solicitud, usuario y mes, con corte automático (*circuit breaker*) al alcanzar el presupuesto máximo. | Prueba de límite presupuestario bloquea llamadas excedentes con error controlado. |
