# AUREVION — Requisitos Funcionales (Functional Requirements)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 2 superado el 27/12/2026 — Piloto KYC/Compliance)  
**Documentos relacionados:** [`ACTORS-AND-ROLES.md`](./ACTORS-AND-ROLES.md) | [`NON-FUNCTIONAL-REQUIREMENTS.md`](./NON-FUNCTIONAL-REQUIREMENTS.md) | [`REQUIREMENTS-TRACEABILITY.md`](./REQUIREMENTS-TRACEABILITY.md)

> **Convención de prioridad:** `MUST` (imprescindible MVP — Piloto KYC/Compliance), `SHOULD` (deseable MVP o diferido controlado a Fase 2), `COULD` (V2 / evolución). Todas las decisiones `Q-01` a `Q-14` están cerradas en [`DECISION-LOG.md`](../00-FOUNDATION/DECISION-LOG.md).

---

## 1. Dominio de Ingestión y Normalización (`RF-ING`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-001** | `MUST` | El sistema debe permitir ingerir archivos estructurados (`CSV`, `JSON`) y documentos textuales (`PDF` con texto extraíble, `TXT`, `MD`) de forma manual y por lotes controlados. | Archivo ingerido genera registro en tabla de documentos con hash SHA-256, metadatos y estado de procesamiento. |
| **RF-002** | `MUST` | Cada carga debe validar esquema, detectar duplicados exactos por hash criptográfico y registrar el **linaje de origen** (fuente, fecha, usuario/proceso, versión). | Carga duplicada no crea copias redundantes y conserva referencia al lote de ingestión. |
| **RF-003** | `MUST` | El pipeline de ingestión debe segmentar (*chunking*) documentos extensos en fragmentos trazables (posición/página/offset) y generar su representación textual (`tsvector` ES/EN) y vectorial (`embedding`) de forma asíncrona controlada. | Cada fragmento enlaza a su documento padre y es recuperable tanto por FTS como por `pgvector`. |
| **RF-004** | `SHOULD` | El sistema debe soportar mapeo configurable de columnas/campos hacia entidades y relaciones de la ontología sin requerir cambios de código por cada fuente simple. | Una plantilla de mapeo JSON transforma un CSV de prueba en entidades y enlaces válidos. |
| **RF-005** | `COULD` | Conectores programados hacia fuentes externas empresariales (APIs REST, almacenes de archivos, ERP/CRM) en V2. | Fuera del MVP; diseñado como interfaz de conectores en `LOGICAL-ARCHITECTURE.md`. |

---

## 2. Dominio de Ontología: Entidades, Relaciones y Casos (`RF-ONT`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-006** | `MUST` | El sistema debe gestionar un catálogo extensible de **Entidades** tipadas (ej. Persona, Organización, Activo, Cuenta, Ubicación, Evento) con atributos núcleo estructurados y atributos dinámicos en `JSONB`. | CRUD de entidades con validación de tipo y consulta filtrada por atributos `JSONB`. |
| **RF-007** | `MUST` | El sistema debe gestionar **Relaciones (Enlaces) dirigidas y tipadas** entre entidades, incluyendo `relation_type`, `weight`/confianza, `valid_from` / `valid_to` (temporalidad), nivel de riesgo y referencia obligatoria a la(s) evidencia(s) de soporte. | Creación y consulta de enlaces con verificación de integridad referencial y ventana temporal. |
| **RF-008** | `MUST` | El sistema debe asociar **Documentos/Evidencias** a una o múltiples entidades, relaciones o eventos, conservando citas exactas (*provenance*) que respalden cada afirmación. | Desde cualquier entidad o relación se navega al documento fuente y fragmento que la sustenta. |
| **RF-009** | `MUST` | El sistema debe permitir crear y gestionar **Casos de Investigación** que agrupen entidades, subgrafos, documentos, notas analíticas, estado (`open`, `in_review`, `closed`) y participantes autorizados. | Un analista crea un caso, vincula objetos y solo los participantes/roles autorizados acceden a él. |
| **RF-010** | `SHOULD` | El sistema debe soportar **versionado lógico** (historial de cambios) y **borrado lógico (`soft delete`)** de entidades y relaciones para preservar la integridad histórica de investigaciones. | Un cambio o baja lógica conserva la versión previa consultable por auditores. |
| **RF-011** | `COULD` | Resolución y fusión asistida de entidades duplicadas (*entity resolution*) con aprobación humana. | Propuesto para V2; el esquema incluye tabla de alias/identificadores externos desde V1. |

---

## 3. Dominio de Búsqueda Híbrida (`RF-BUS`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-012** | `MUST` | El sistema debe ofrecer **búsqueda textual bilingüe** (español e inglés) con normalización morfológica/stemming y ranking de relevancia (`ts_rank_cd`) sobre documentos y descripciones de entidades. | Consultas con plurales y variaciones en ES/EN devuelven resultados rankeados usando índice GIN. |
| **RF-013** | `MUST` | El sistema debe ofrecer **búsqueda semántica vectorial** mediante `pgvector` sobre fragmentos de documentos y perfiles de entidades, utilizando distancia coseno e índice aproximado configurable (`HNSW` por defecto). | Consulta semántica devuelve top-K respetando el umbral de `Recall@10` aprobado (`Q-04`). |
| **RF-014** | `MUST` | El sistema debe combinar búsqueda textual, búsqueda semántica y **filtros estructurados** (tipo de entidad, nivel de riesgo, rango temporal, atributos `JSONB`, idioma y permisos ABAC) en una **búsqueda híbrida** con fusión de ranking (Reciprocal Rank Fusion — RRF). | Una consulta única combina texto libre + similitud semántica + filtros exactos devolviendo resultados unificados y autorizados. |
| **RF-015** | `SHOULD` *(Diferido a Fase 2 — `ADR-018`)* | Tolerancia a errores tipográficos (`pg_trgm`) y diccionario de sinónimos de negocio en búsqueda textual. | Activado en Fase 2 tras superar benchmark dedicado de impacto en latencia e índice. |

---

## 4. Dominio de Exploración de Grafos (`RF-GRF`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-016** | `MUST` | El sistema debe permitir explorar la vecindad de una entidad hasta **N saltos configurables** (por defecto 1–4 saltos) en grafos que contengan **ciclos reales**, garantizando terminación segura mediante `WITH RECURSIVE ... CYCLE`. | Recorrido de 4 saltos en grafo cíclico finaliza sin bucle infinito y devuelve nodos, profundidad y ruta. |
| **RF-017** | `MUST` | Las consultas de grafo deben soportar **filtros durante el recorrido** por tipo de relación, nivel de riesgo, ventana temporal (`valid_from`/`valid_to`) y permisos ABAC del usuario, aplicando límites máximos de expansión (*fan-out cap*) para evitar explosión combinatoria. | Consulta filtrada poda ramas no autorizadas o fuera de criterio antes de expandir el siguiente salto. |
| **RF-018** | `SHOULD` | El sistema debe identificar caminos más cortos o conexiones indirectas entre dos entidades seleccionadas dentro del límite de profundidad configurado (≤ 4 saltos en MVP). | Dadas dos entidades `A` y `B`, devuelve las rutas válidas existentes respetando permisos. |

---

## 5. Dominio de Agentes de IA Controlados (`RF-IA`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-019** | `MUST` | El sistema debe proveer un orquestador de **agentes de IA con herramientas controladas** (lista blanca explícita: buscar documentos, consultar ficha de entidad, expandir grafo, resumir caso). | El agente solo invoca herramientas registradas y validadas por esquema; cualquier intento fuera de lista blanca es rechazado. |
| **RF-020** | `MUST` | Toda respuesta generada por un agente debe incluir **citas verificables** a las entidades, relaciones o fragmentos de documentos consultados, indicando explícitamente cuando no existe evidencia suficiente. | Cada afirmación clave referencia IDs reales del sistema; prohibido fabricar IDs inexistentes. |
| **RF-021** | `MUST` | En el MVP (`ADR-016`), los agentes operan en modo **solo lectura y borrador (`agent_drafts`)**: pueden proponer nuevas entidades, enlaces o notas de caso, pero ninguna escritura se persiste en la ontología principal sin aprobación explícita de un usuario humano (*Human-in-the-Loop*). | Las propuestas del agente se guardan en `agent_drafts` con estado `pending_approval` y requieren acción humana para confirmarse. |
| **RF-022** | `MUST` | La capa de IA debe operar a través de una **interfaz desacoplada de proveedor** que soporte modelos remotos con límite de coste y, de forma opcional futura, modelos locales en GPU (`RTX 5070`) sin cambiar la lógica de negocio. | Cambiar de proveedor/modelo solo requiere configuración del adaptador, sin modificar los módulos de dominio. |

---

## 6. Dominio de Auditoría, Seguridad y Administración (`RF-AUD`)

| ID | Prioridad | Requisito Funcional | Criterio de Verificación |
| :--- | :--- | :--- | :--- |
| **RF-023** | `MUST` | El sistema debe registrar en una **bitácora de auditoría inmutable (append-only)** todas las acciones de autenticación, consultas sensibles, modificaciones de ontología e invocaciones completas de agentes (prompt de sistema/usuario resumido, herramientas invocadas, parámetros, IDs accedidos, tokens/latencia y salida). | Un auditor consulta la traza completa de cualquier sesión de agente y verifica integridad temporal. |
| **RF-024** | `MUST` | El sistema debe aplicar control de acceso RBAC/ABAC en todas las capas (API, consultas SQL, búsquedas vectoriales, recorridos de grafo y herramientas de IA). | Pruebas automatizadas confirman que un usuario sin clearance `confidential` recibe 0 resultados de objetos confidenciales vía API, FTS, vector y agente. |
| **RF-025** | `SHOULD` | El sistema debe permitir exportar un **paquete de caso / reporte analítico** (`JSON` o `Markdown`) con sus evidencias y citas, dejando registro en auditoría. | Exportación incluye metadatos de clasificación, fecha y usuario exportador. |
