# AUREVION — Visión y Alcance (Vision & Scope)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 1 superado el 27/12/2026)  
**Documentos relacionados:** [`PROJECT-CHARTER.md`](./PROJECT-CHARTER.md) | [`OPEN-QUESTIONS.md`](./OPEN-QUESTIONS.md) | [`FUNCTIONAL-REQUIREMENTS.md`](../01-REQUIREMENTS/FUNCTIONAL-REQUIREMENTS.md)

---

## 1. Declaración de Visión

Construir una plataforma empresarial abierta, modular y auditable que permita a organizaciones de cualquier tamaño transformar fuentes de datos dispersas (documentos, registros transaccionales, eventos y reportes) en un **grafo vivo de entidades, relaciones y evidencias**, explotable mediante **búsqueda híbrida** y **agentes de IA seguros**, operable inicialmente en infraestructura local y escalable hacia un modelo híbrido sin *vendor lock-in*.

---

## 2. Horizonte Evolutivo

| Horizonte | Fase Objetivo | Capacidades Clave | Modelo de Operación |
| :--- | :--- | :--- | :--- |
| **Corto Plazo (MVP / V1)** | Núcleo analítico local-first (Piloto KYC/Compliance) | Ingestión controlada de documentos/registros, ontología de terceros y proveedores (entidades, enlaces tipados con ciclos, evidencias, casos), búsqueda híbrida en PostgreSQL 17 + `pgvector`, exploración de grafos hasta 4 saltos, agentes de IA de solo lectura/borrador (HITL) con trazas auditables y control de acceso RBAC/ABAC. | Local en Docker/WSL2 (unidad `D:`) con proveedor de IA desacoplado *local-first* (\$0 API en dev; `Ollama`/CUDA tras `BENCH-008`). |
| **Mediano Plazo (V2)** | Plataforma empresarial híbrida | Conectores automatizados de ingestión, resolución/fusión asistida de entidades duplicadas, alertas basadas en reglas y grafos, colaboración multiusuario en casos de investigación, inferencia local GPU validada (si se aprueba) o enrutamiento híbrido de modelos, observabilidad completa. | Híbrido (datos sensibles on-premise/local + servicios gestionados o nube controlada). |
| **Largo Plazo (V3+)** | Ecosistema multiárea escalable | Federado multi-tenant, políticas ABAC avanzadas por atributo y clasificación de seguridad, motores especializados solo si los umbrales de escala superan a PostgreSQL 17, SDK de extensiones/conectores y flujos multiagente supervisados. | Híbrido / Cloud-agnostic de alta disponibilidad. |

---

## 3. Alcance del MVP (In-Scope)

El alcance aprobado para la primera versión funcional (centrado en la vertical piloto **KYC/Compliance** — `ADR-013` / `Q-01`, para un volumen piloto de ≤ `50 000` entidades, `200 000` aristas y `50 000` documentos, proyectado a ≤ `500 000` documentos en 12 meses — `Q-02`) incluye:

1. **Ingestión y Normalización:** Carga manual y por lotes (CSV, JSON, PDF/texto plano) con extracción de metadatos, registro de linaje y almacenamiento en PostgreSQL 17.
2. **Ontología de Negocio:** Gestión de Entidades (Personas, Organizaciones, Activos, Cuentas, Ubicaciones, Eventos), Relaciones tipadas con peso y vigencia temporal, Documentos/Evidencias y Casos de Investigación.
3. **Búsqueda Híbrida Unificada:** Búsqueda combinada sobre PostgreSQL 17: texto completo bilingüe (español/inglés con `tsvector` + GIN), filtros estructurados (`JSONB` + GIN / B-tree) y similitud semántica (`pgvector` HNSW/IVFFlat) con fusión de ranking (RRF).
4. **Exploración de Grafos:** Consultas de vecindad y recorridos multi-salto (hasta 4 saltos validados) usando `WITH RECURSIVE ... CYCLE`, filtrados por tipo de relación, nivel de riesgo y permisos del usuario.
5. **Agentes de IA Controlados:** Agentes capaces de ejecutar herramientas de lectura/consulta predefinidas sobre la ontología y búsqueda híbrida, generando resúmenes citados con trazabilidad de cada paso, sin capacidad de modificar datos críticos sin aprobación humana (*human-in-the-loop*).
6. **Seguridad y Auditoría Base:** Autenticación, autorización RBAC + atributos básicos (ABAC), aislamiento de datos por nivel de acceso y bitácora inmutable de acciones humanas y de agentes.

---

## 4. Fuera de Alcance Explícito (Non-Goals del MVP)

Para evitar sobreingeniería, sobrecostes y dispersión técnica, los siguientes elementos quedan **explícitamente excluidos** del MVP:

- **Motores de base de datos adicionales:** No se desplegarán Neo4j, JanusGraph, Elasticsearch, OpenSearch, Qdrant, Pinecone ni Milvus en el MVP, salvo evidencia cuantitativa de cuello de botella en PostgreSQL 17.
- **Arquitectura de microservicios distribuidos:** No se implementará Kubernetes, service mesh ni decenas de repositorios/contenedores; se opta por un **monolito modular** preparado para evolucionar.
- **Agentes autónomos con escritura sin supervisión:** Ningún agente podrá eliminar registros, alterar permisos ni ejecutar comandos de sistema operativo o shell.
- **Streaming en tiempo real de ultra-baja latencia (Kafka/Flink):** La ingestión inicial será síncrona/asíncrona por lotes o colas ligeras dentro del stack mínimo.
- **Replicación de UI compleja tipo mapa geoespacial 3D o GIS avanzado:** La visualización inicial se enfocará en búsqueda, fichas de entidades, tabla de evidencias y exploración interactiva de grafos 2D.
- **Garantías de alta disponibilidad multi-región (HA 99.99 %):** El MVP valida funcionalidad, modelo de datos y seguridad en entorno local-first antes de invertir en topologías HA de producción.
- **Entrenamiento o fine-tuning de LLMs propios:** Solo se contempla inferencia mediante modelos existentes (API externa controlada o runtime local futuro una vez validado CUDA/Ollama).

---

## 5. Vertical Piloto Aprobada para el MVP (`ADR-013` / `Q-01`)

Se aprobó **CU-01** como vertical piloto del MVP, manteniendo la ontología extensible para incorporar `CU-02` y `CU-03` en versiones posteriores:

| ID | Vertical | Estado | Entidades Principales | Valor Diferencial de AUREVION |
| :--- | :--- | :---: | :--- | :--- |
| **CU-01** | **Debida Diligencia, Riesgo de Terceros y Proveedores (KYC/Compliance)** | **PILOTO MVP APROBADO** | Organizaciones, Proveedores, Socios/Beneficiarios, Contratos, Incidentes, Documentos de evidencia | Detección de relaciones indirectas y ciclos (hasta 4 saltos), alertas de riesgo y trazabilidad documental. |
| **CU-02** | **Inteligencia Comercial y Gestión de Conocimiento Corporativo** | Futuro (V2) | Clientes, Proyectos, Productos, Reuniones, Propuestas | Búsqueda híbrida bilingüe + agentes que sintetizan historial completo con citas verificables. |
| **CU-03** | **Investigación Operativa / Fraude Interno / Auditoría** | Futuro (V2) | Cuentas, Transacciones, Empleados, Proveedores, Eventos | Detección de ciclos, patrones anómalos en grafos y gestión estructurada de Casos de Investigación. |
