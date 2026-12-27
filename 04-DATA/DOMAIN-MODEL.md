# AUREVION — Modelo Conceptual de Dominio (Domain Model)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 3 superado el 27/12/2026 — Piloto KYC/Compliance)  
**Documentos relacionados:** [`ENTITY-RELATIONSHIPS.md`](./ENTITY-RELATIONSHIPS.md) | [`SEARCH-STRATEGY.md`](./SEARCH-STRATEGY.md) | [`DATA-LIFECYCLE.md`](./DATA-LIFECYCLE.md)

---

## 1. Visión Ontológica (Inspiración Conceptual Gotham para Negocios)

La ontología de AUREVION organiza toda la información empresarial alrededor de **seis agregados conceptuales fundamentales** que permiten conectar datos estructurados y no estructurados con trazabilidad completa (*provenance*):

1. **Entidades (`Entity`):** Objetos de negocio con identidad propia (Persona, Organización, Cuenta, Contrato, Activo, Producto, Ubicación). Poseen atributos núcleo tipados y atributos extensibles en `JSONB`.
2. **Relaciones / Enlaces (`Relation`):** Conexiones dirigidas y tipadas entre dos entidades (`OWNS`, `EMPLOYS`, `TRANSACTS_WITH`, `SUPPLIES`, `LOCATED_AT`, `RELATED_TO`), enriquecidas con peso/confianza, nivel de riesgo y ventana temporal (`valid_from` / `valid_to`).
3. **Documentos y Fragmentos (`Document` / `DocumentChunk`):** Fuentes primarias de evidencia (PDF, reportes, correos, registros CSV/JSON) y sus segmentos indexables tanto en texto completo (ES/EN) como en espacio vectorial (`768` dim.).
4. **Eventos (`Event`):** Hechos fechados y verificables (transacción, reunión, incidente, firma de contrato, alerta) vinculados a una o más entidades y soportados por documentos.
5. **Casos de Investigación (`InvestigationCase`):** Espacios de trabajo analítico que agrupan entidades, subgrafos, eventos, documentos, notas y participantes autorizados para responder una pregunta de negocio o auditoría.
6. **Trazas de Agentes (`AgentRun` / `AgentStep`):** Registro inmutable de cada sesión de agente de IA, herramientas invocadas, recursos accedidos, citas emitidas y propuestas en borrador pendientes de aprobación humana.

---

## 2. Diagrama Entidad-Relación Conceptual (Mermaid)

```mermaid
erDiagram
    TENANT ||--o{ USER_ACCOUNT : contiene
    TENANT ||--o{ ENTITY : aisla
    TENANT ||--o{ DOCUMENT : aisla
    TENANT ||--o{ INVESTIGATION_CASE : aisla

    ENTITY_TYPE ||--o{ ENTITY : clasifica
    ENTITY ||--o{ ENTITY_ALIAS : tiene_alias
    ENTITY ||--o{ RELATION : es_origen
    ENTITY ||--o{ RELATION : es_destino
    ENTITY ||--o{ EVENT_PARTICIPANT : participa_en

    EVENT ||--o{ EVENT_PARTICIPANT : involucra
    DOCUMENT ||--o{ DOCUMENT_CHUNK : se_segmenta_en
    DOCUMENT ||--o{ EVIDENCE_LINK : respalda
    ENTITY ||--o{ EVIDENCE_LINK : citado_en
    RELATION ||--o{ EVIDENCE_LINK : sustentado_por
    EVENT ||--o{ EVIDENCE_LINK : documentado_por

    INVESTIGATION_CASE ||--o{ CASE_ITEM : agrupa
    INVESTIGATION_CASE ||--o{ CASE_MEMBER : autoriza
    USER_ACCOUNT ||--o{ CASE_MEMBER : colabora

    USER_ACCOUNT ||--o{ AGENT_RUN : delega
    INVESTIGATION_CASE ||--o{ AGENT_RUN : contextualiza
    AGENT_RUN ||--o{ AGENT_STEP : registra
    AGENT_RUN ||--o{ AGENT_PROPOSAL : sugiere
    USER_ACCOUNT ||--o{ AUDIT_LOG : ejecuta
```

---

## 3. Reglas de Integridad Conceptual

- **Evidencia primero (*Evidence-First*):** Toda relación de riesgo o afirmación analítica generada en AUREVION debe poder enlazarse mediante `EVIDENCE_LINK` a al menos un `DOCUMENT` o `DOCUMENT_CHUNK` con ubicación verificable (página, offset o fila).
- **Temporalidad explícita:** Las relaciones y eventos portan fechas de validez de negocio (`valid_from`, `valid_to`) independientes de las fechas técnicas de registro (`created_at`, `updated_at`), habilitando análisis histórico (*as-of*).
- **Seguridad transversal:** `ENTITY`, `RELATION`, `DOCUMENT`, `EVENT` e `INVESTIGATION_CASE` heredan los atributos ABAC (`tenant_id`, `classification_level`, `acl_tags`).
- **Extensibilidad sin migraciones constantes:** Las propiedades específicas de la vertical piloto **KYC/Compliance** (`ADR-013`, p. ej. razón social, identificación fiscal, país de riesgo, listas de sanciones, contratos) residen en `attributes JSONB` validadas contra reglas de dominio, manteniendo el núcleo listo para otras verticales.
