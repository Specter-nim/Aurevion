# AUREVION — Criterios de Aceptación y Compuertas de Calidad (Acceptance Criteria)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026)  
**Documentos relacionados:** [`PHASES.md`](./PHASES.md) | [`MILESTONES.md`](./MILESTONES.md) | [`REQUIREMENTS-TRACEABILITY.md`](../01-REQUIREMENTS/REQUIREMENTS-TRACEABILITY.md)

---

## 1. Definition of Ready (DoR) — Antes de Iniciar Cualquier Fase de Código

Una fase de implementación solo está lista para comenzar cuando:
1. Todos los requisitos (`RF`/`RNF`) y ADRs asociados a la fase están **aprobados** sin decisiones bloqueantes abiertas.
2. El esquema de datos afectado y los contratos de API están documentados en `04-DATA/` y `03-ARCHITECTURE/`.
3. Existe un dataset de prueba reproducible (sintético o anonimizado) y criterios medibles de aceptación definidos antes de escribir la primera línea de código.
4. La fase anterior superó completamente su *Definition of Done*.

---

## 2. Definition of Done (DoD) — Para Cerrar Cualquier Fase o Hito

Ninguna fase se declara terminada hasta verificar **todos** los siguientes puntos:
1. **Pruebas funcionales y de seguridad:** 100 % de pruebas unitarias, integración y autorización RBAC/ABAC en verde (incluyendo pruebas negativas de acceso denegado).
2. **Cero fugas de secretos y seguridad local:** Escaneo de secretos limpio, servicios locales escuchando exclusivamente en `127.0.0.1` y tablas de `audit` verificadas como `append-only`.
3. **Cumplimiento del presupuesto de recursos (`ADR-002`):** Ejecución bajo carga de la fase mantiene el host local **≤ 70 % sostenido**, sin alcanzar el corte preventivo del `75 %`, con `OOMKilled=false` y `ExitCode=0` al detener contenedores.
4. **Cero afectación a infraestructura histórica:** Inventario de recursos Docker históricos y unidad `C:` intactos.
5. **Documentación sincronizada:** Cualquier ajuste descubierto durante implementación se refleja en `DECISION-LOG.md` y en los documentos de arquitectura/operación antes de cerrar la fase.

---

## 3. Pruebas Obligatorias de Regresión y Rendimiento por Compuerta

| Compuerta | Prueba Obligatoria | Umbral Mínimo de Aprobación |
| :--- | :--- | :--- |
| **Salida Fase 1 → Fase 2** | Prueba de restauración **`BENCH-009`** + auditoría de permisos `aurevion_app` vs. `audit` | Restauración completa con `ExitCode=0`, conteo exacto de registros y rechazo de `UPDATE`/`DELETE` en `audit.audit_events`. |
| **Salida Fase 2 → Fase 3** | Benchmark integrado **`BENCH-010`** (dataset piloto bilingüe + embeddings reales `768` dim. + grafos con ciclos + filtros ABAC) | FTS P95 ≤ `50 ms`, Vector P95 ≤ `100 ms`, Híbrida RRF P95 ≤ `250 ms`, Grafo 4 saltos P95 ≤ `100 ms`, `Recall@10` ≥ umbral aprobado (`Q-04`), host ≤ `70 %`. |
| **Salida Fase 3 → Fase 4** | Suite adversaria de **Prompt Injection** + verificación de citas + prueba de *circuit breaker* de costes | `0` ejecuciones de herramientas fuera de lista blanca, `0` fugas de documentos `restricted`, `100 %` de citas correspondientes a IDs reales y bloqueo exacto al tope de presupuesto. |
| **Salida Fase 4 → Piloto / Híbrido** | Prueba extremo a extremo del caso de uso piloto (`Q-01`) + despliegue limpio reproducible | Flujo completo Ingestión → Ontología → Búsqueda → Grafo → Agente HITL → Exportación auditada funcionando en entorno limpio. |

---

## 4. Estado de Certificación de Arquitectura (Fases 0–6 al 28/12/2026)

| Dimensión / Compuerta | Estado | Evidencia / Pendiente |
| :--- | :---: | :--- |
| **Fases 0–5 (Core, Grafos `CYCLE`, Híbrida RRF, Agentes HITL, UI Next.js, JWT + RLS)** | `CERTIFICADO (LOCAL)` | Suite unitaria + integración real PostgreSQL 17 + `pgvector 1.0.0`, `pnpm typecheck`, `pnpm build` standalone y respaldo `SHA-256` (`VERIFY_OK`). |
| **Fase 6 — Separación `aurevion_admin` vs. `aurevion_app` (`NOBYPASSRLS`) y builds multi-stage** | `CERTIFICADO` | Verificado en E2E real bajo `aurevion_app` (`rolsuper=false`, `rolbypassrls=false`) y builds Docker `aurevion-backend:verify` / `aurevion-frontend:verify`. |
| **Fase 7 / `BENCH-008` — Inferencia Local GPU (`RTX 5070` + `Ollama 0.40.26`)** | `COMPLETADO` | `nomic-embed-text` (`768`d, warm `18 ms`) + `llama3.1:8b` (warm `1 642 ms`, `111.45 tok/s`), `58.55 °C` y `7 355 / 12 227 MiB` (`60.1 %` VRAM). Integrado vía `OllamaEmbeddingProvider` y `OllamaLLMProvider`. |
| **Despliegue Productivo en VPS Linux + TLS real + `BENCH-009` restore** | `PENDIENTE` | Listo para aprovisionamiento en VPS Linux con `deploy/docker-compose.hybrid.yml` y `deploy/nginx.conf.example`. |
