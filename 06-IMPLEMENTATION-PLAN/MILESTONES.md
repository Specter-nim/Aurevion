# AUREVION — Hitos, Dependencias y Riesgos Técnicos (Milestones)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026)  
**Documentos relacionados:** [`PHASES.md`](./PHASES.md) | [`ACCEPTANCE-CRITERIA.md`](./ACCEPTANCE-CRITERIA.md) | [`DECISION-LOG.md`](../00-FOUNDATION/DECISION-LOG.md)

---

## 1. Tabla Maestra de Hitos Verificables

| ID Hito | Fase | Hito Verificable | Dependencias | Artefacto de Evidencia |
| :--- | :---: | :--- | :--- | :--- |
| **M0.1** | Fase 0 | Aprobación de Gates 1–4 y cierre de `Q-01` a `Q-14` (`COMPLETADO`) | Revisión del propietario | `DECISION-LOG.md` v2.0 con `ADR-001` a `ADR-019` aprobados |
| **M0.2** | Fase 0 | Validación de respaldo/restauración (`BENCH-009`) y, si aplica, GPU local (`BENCH-008`) | `M0.1` (`Q-06`, `Q-12`) | Informes `COMPLETED` en `D:\Aurevion-Benchmarks` |
| **M1.1** | Fase 1 | Esquema PG17 (`tenants`, `entities`, `entity_relationships`, `documents`, `document_embeddings`, `cases`, `audit_logs`, `agent_drafts`) + `docker-compose.dev.yml` | `M0.1` (`Q-03`, `Q-10`) | Migración `migrations/0001_initial_schema.sql` validada + test de integridad |
| **M1.2** | Fase 1 | API base de Ontología, Casos y Seguridad RBAC/ABAC | `M1.1` | Suite de pruebas unitarias e integración de permisos |
| **M2.1** | Fase 2 | Pipeline de Ingestión (SHA-256, chunking, FTS ES/EN, embeddings `768` dim.) | `M1.2`, `Q-05` | Carga exitosa de dataset piloto bilingüe con linaje |
| **M2.2** | Fase 2 | Búsqueda Híbrida RRF + Exploración de Grafos `CYCLE` con ABAC | `M2.1` | **`BENCH-010` aprobado** (latencia P95 + `Recall@10` real) |
| **M3.1** | Fase 3 | Orquestador de Agentes con lista blanca, citas verificadas y HITL | `M2.2`, `Q-06`, `Q-11` | Trazas completas `agent_runs`/`agent_steps` + test anti-inyección |
| **M4.1** | Fase 4 | Interfaz Web Analítica (Búsqueda, Entidades, Grafo 2D, Casos, Aprobaciones) | `M3.1` | Demo extremo a extremo del caso de uso piloto (`Q-01`) |
| **M4.2** | Fase 4 | Paquete de Despliegue Híbrido Portable y Auditoría Final MVP (`COMPLETADO`) | `M4.1`, `Q-08` | `deploy/docker-compose.hybrid.yml`, Dockerfiles multi-stage y scripts `SHA-256` |
| **M5.1** | Fase 5 | Endurecimiento Productivo: Auth JWT (`HS256`), Rate Limit y RLS Multitenant (`COMPLETADO`) | `M4.2` | `migrations/0002_auth_and_rls.sql`, `/api/v1/auth/*`, `/login` y `test_postgres_phase5_rls.py` |
| **M6.1** | Fase 6 | Certificación de Stack Híbrido (`aurevion_admin` vs. `aurevion_app`), `init-app-role.sh` y E2E `NOBYPASSRLS` (`COMPLETADO`) | `M5.1` | `deploy/init-app-role.sh`, `test_postgres_phase6_e2e.py`, builds multi-stage certificados |
| **M7.1** | Fase 7 | `BENCH-008` (Ollama `0.40.26` en RTX 5070) e integración real de `OllamaEmbeddingProvider` + `OllamaLLMProvider` (`COMPLETADO`) | `M6.1` | `02-BENCHMARKS/BENCH-008-OLLAMA-RTX5070.md`, `test_phase7_ollama_unit.py`, `test_ollama_live_phase7.py` |
| **M8.1** | Post-MVP | Despliegue real en VPS Linux con TLS y prueba `BENCH-009` de restauración (`PENDIENTE`) | `M7.1` | VPS Linux operativo con `deploy/docker-compose.hybrid.yml` y `nginx.conf` |

---

## 2. Registro de Riesgos Técnicos y Mitigaciones

| ID Riesgo | Descripción del Riesgo | Probabilidad | Impacto | Mitigación Planificada |
| :--- | :--- | :---: | :---: | :--- |
| **RSK-01** | **Degradación de `Recall@10` al combinar HNSW con filtros ABAC muy selectivos** | Media | Alto | Activar escaneo iterativo de `pgvector`, sobre-muestreo antes de RRF y validar obligatoriamente en `BENCH-010` sobre embeddings reales. |
| **RSK-02** | **Saturación del host local (> 70–75 %) durante indexación + desarrollo + apps Windows** | Media | Alto | Aplicar cuotas estrictas por contenedor (`RESOURCE-BUDGETS.md`), procesar embeddings por lotes regulados y activar alertas/pausa automática en `70 %/75 %`. |
| **RSK-03** | **Explosión combinatoria en recorridos de grafo sobre entidades súper-conectadas (*supernodes*)** | Media | Medio | Imponer `max_depth <= 4`, *fan-out cap* por salto, `max_nodes` global y `statement_timeout = 5s`. |
| **RSK-04** | **Prompt Injection indirecto desde documentos PDF/CSV ingeridos** | Media | Crítico | Delimitar evidencias como `UNTRUSTED_DATA`, restringir agentes a herramientas de lectura/borrador HITL y ejecutar pruebas adversarias en `M3.1`. |
| **RSK-05** | **Sobrecoste inesperado por llamadas a APIs externas de LLM/embeddings** | Baja | Medio | Contabilidad estricta de tokens + *circuit breaker* de presupuesto mensual (`RNF-018`) + opción de embeddings locales en `RTX 5070`. |
| **RSK-06** | **Incompatibilidad o alto consumo térmico/VRAM al habilitar `RTX 5070` local** | Media | Medio | No acoplar el MVP a GPU local; exigir superación previa de `BENCH-008` manteniendo margen sobre `12 227 MiB` y techo de host. |
