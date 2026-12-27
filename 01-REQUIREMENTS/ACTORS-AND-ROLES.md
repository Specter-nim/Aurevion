# AUREVION — Actores, Roles y Modelo de Permisos (Actors & Roles)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 2 superado el 27/12/2026)  
**Documentos relacionados:** [`FUNCTIONAL-REQUIREMENTS.md`](./FUNCTIONAL-REQUIREMENTS.md) | [`SECURITY-ARCHITECTURE.md`](../03-ARCHITECTURE/SECURITY-ARCHITECTURE.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Principios de Control de Acceso

AUREVION aplica un modelo híbrido **RBAC + ABAC** (Control de Acceso Basado en Roles complementado por Atributos) bajo el principio de **mínimo privilegio**:
1. **RBAC** define qué acciones del sistema puede invocar un actor (ej. leer, ingerir, editar ontología, administrar roles, aprobar propuestas de IA).
2. **ABAC** restringe sobre qué registros concretos (entidades, relaciones, documentos, casos) aplica el permiso, evaluando atributos como `tenant_id`, `classification_level` (`public`, `internal`, `confidential`, `restricted`), `department/area` y membresía en un `case_id`.
3. **Permisos heredados en grafos y agentes:** Ninguna consulta de grafo (`WITH RECURSIVE`), búsqueda híbrida ni herramienta ejecutada por un agente de IA puede devolver, inferir ni resumir nodos, aristas o documentos que el usuario invocante no tenga permiso de leer.

---

## 2. Catálogo de Actores Humanos y de Sistema

| ID Actor | Nombre del Rol | Tipo | Descripción Funcional |
| :--- | :--- | :--- | :--- |
| **ACT-01** | **Administrador del Sistema (`system_admin`)** | Humano | Gestiona usuarios, roles, políticas de clasificación, cuotas de IA, conectores y auditoría global. No modifica evidencias inmutables ni borra registros de auditoría. |
| **ACT-02** | **Ingeniero / Curador de Datos (`data_steward`)** | Humano | Ejecuta ingestión de fuentes, define/actualiza tipos de entidades y relaciones en la ontología, valida normalización y resuelve duplicados. |
| **ACT-03** | **Analista / Investigador (`analyst`)** | Humano | Usuario principal de negocio: realiza búsquedas híbridas, explora grafos, crea y gestiona Casos de Investigación, anota evidencias e invoca agentes de IA sobre sus casos autorizados. |
| **ACT-04** | **Revisor / Aprobador (`reviewer`)** | Humano | Revisa y aprueba cambios sensibles en la ontología, propuestas generadas por agentes de IA (*human-in-the-loop*) y cierres de casos. |
| **ACT-05** | **Lector / Auditor (`auditor_viewer`)** | Humano | Acceso de solo lectura a casos autorizados y a la bitácora completa de auditoría (acciones humanas y trazas de agentes). |
| **ACT-06** | **Agente de IA (`ai_agent`)** | Sistema | Actor no humano que actúa **siempre delegado en nombre de un usuario autenticado (`on-behalf-of`)**, heredando como techo los permisos del usuario y restringido a una lista blanca de herramientas. |
| **ACT-07** | **Proceso de Ingestión (`ingestion_worker`)** | Sistema | Cuenta de servicio interna con permisos acotados exclusivamente a insertar/actualizar en zona de ingestión, generar índices/embeddings y registrar linaje. |

---

## 3. Matriz de Permisos por Dominio (RBAC Base)

| Dominio / Capacidad | `system_admin` | `data_steward` | `analyst` | `reviewer` | `auditor_viewer` | `ai_agent` *(delegado)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Gestión de usuarios, roles y políticas | CRUD | — | — | — | R | — |
| Ingestión de fuentes y documentos | R | CRUD | C *(en sus casos)* | R | R | — |
| Esquema de ontología (tipos de entidad/enlace) | CRUD | CRUD | R | R / Aprobar | R | R |
| Instancias de entidades y relaciones | R | CRUD | CR / Proponer U | R / Aprobar U | R | R / Proponer borrador* |
| Búsqueda híbrida y exploración de grafos | R *(según ABAC)* | R *(según ABAC)* | R *(según ABAC)* | R *(según ABAC)* | R *(según ABAC)* | R *(techo = usuario)* |
| Casos de investigación y notas | R *(metadatos)* | R | CRUD *(propios/asignados)* | R / Aprobar cierre | R | Proponer borrador* |
| Invocación de herramientas de agentes | Configuración | Sí | Sí | Sí | — | Ejecuta whitelist |
| Bitácora de auditoría y trazas de agentes | R *(inmutable)* | R *(propias)* | R *(propias)* | R *(casos)* | R *(completa)* | W *(solo append sistema)* |

*\*Nota sobre `ai_agent` (`ADR-016` / `Q-11`):* En el MVP la autonomía queda fijada en **solo lectura y propuestas en borrador (`agent_drafts`)** que requieren confirmación humana obligatoria (*Human-in-the-Loop*) antes de persistir cambios.

---

## 4. Permisos a Nivel de Entidad, Relación y Documento (ABAC)

Cada objeto persistido (entidad, enlace, documento, evento, caso) porta atributos mínimos de seguridad:
- `tenant_id` (`UUID`): Aislamiento lógico obligatorio en todas las tablas del dominio desde el día 1 (`ADR-015` / `Q-10`); operación monotenant en MVP y preparado para Row-Level Security (RLS) en V2.
- `classification_level`: `public` < `internal` < `confidential` < `restricted`.
- `owner_group` / `acl_tags`: Etiquetas de área o proyecto para compartimentalización.
- `case_scope`: Visibilidad restringida a participantes de un caso específico cuando corresponda.

### Regla de Visibilidad en Grafos
Si una entidad `A` (accesible) está conectada a `C` (accesible) a través de una arista o nodo intermedio `B` (`restricted`, no accesible para el usuario), la consulta recursiva **debe podar `B` durante el recorrido** para evitar fugas de existencia (*side-channel inference*).

---

## 5. Trazabilidad Obligatoria de Acciones

Toda operación relevante (lectura de datos confidenciales, escritura, exportación, consulta de grafo o ejecución de agente) genera un registro inmutable con:
- `event_id`, `timestamp_utc`, `actor_type` (`human` | `ai_agent` | `service`).
- `actor_id` y, en caso de agente, `delegated_by_user_id` + `agent_run_id`.
- `action`, `resource_type`, `resource_id`, `decision` (`allow` | `deny`).
- `context_hash` / parámetros resumidos (sin almacenar secretos ni PII en claro en logs de aplicación).
