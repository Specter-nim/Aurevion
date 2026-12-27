# AUREVION — Ciclo de Vida de los Datos (Data Lifecycle)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 3 superado el 27/12/2026)  
**Documentos relacionados:** [`DOMAIN-MODEL.md`](./DOMAIN-MODEL.md) | [`SECURITY-ARCHITECTURE.md`](../03-ARCHITECTURE/SECURITY-ARCHITECTURE.md) | [`BACKUP-AND-RECOVERY.md`](../05-OPERATIONS/BACKUP-AND-RECOVERY.md)

---

## 1. Etapas del Ciclo de Vida

```mermaid
flowchart LR
    ING["1. Ingestión\nValidación + SHA-256\nLote inmutable"] --> NORM["2. Normalización\nLimpieza + Chunking\nExtracción metadatos"]
    NORM --> IDX["3. Indexación\nJSONB/GIN + FTS ES/EN\nEmbeddings 768 dim."]
    IDX --> ACT["4. Uso Activo\nOntología, Grafos,\nBúsqueda y Agentes"]
    ACT --> VER["5. Versionado\nHistorial lógico\nLinaje preservado"]
    VER --> ARCH["6. Archivado / Baja\nSoft delete + Retención\nPurga controlada PII"]
```

---

## 2. Ingestión, Validación y Linaje (*Data Lineage*)

1. **Registro de Lote (`docs.ingestion_batches`):** Toda carga crea un lote con `batch_id`, fuente de origen, usuario/worker invocante, marca temporal UTC y estado (`received`, `validated`, `indexed`, `failed`).
2. **Deduplicación y Huella Digital:** Cada documento original recibe un hash `SHA-256` antes de persistirse. Si el mismo archivo vuelve a cargarse en el mismo `tenant_id`, se vincula al documento existente evitando duplicación de almacenamiento e índices vectoriales.
3. **Almacenamiento de Binarios:** Los archivos originales (PDF, CSV, JSON) se almacenan en almacenamiento de objetos local en `D:` (o compatible S3 en híbrido), referenciados por URI y hash desde PostgreSQL, evitando inflar la base relacional con blobs binarios grandes.
4. **Linaje de Transformación:** Cada `entity`, `relation` o `document_chunk` conserva `source_batch_id` y `source_document_id`, permitiendo auditar en todo momento de qué archivo y versión provino un dato.

---

## 3. Normalización, Chunking y Versionado de Embeddings

- **Normalización textual:** Limpieza de caracteres de control, detección de idioma (`spanish` / `english`) y preservación de metadatos de ubicación (página/sección/fila).
- **Estrategia de Chunking inicial:** Fragmentos de `400–600` tokens con solapamiento del `10–15 %` (parámetro ajustable según modelo seleccionado en `Q-05`).
- **Versionado de Embeddings:** La columna `embedding_model` registra el identificador exacto del modelo generador. Si en el futuro cambia el modelo de embeddings, el pipeline puede re-indexar de forma incremental por lotes sin pérdida de disponibilidad ni mezcla de espacios vectoriales incompatibles.

---

## 4. Versionado de Ontología y Borrado Lógico (*Soft Delete*)

- **Entidades y Relaciones:** Nunca se destruyen físicamente en operaciones cotidianas de negocio; se marca `deleted_at` y se incrementa `version`. Las consultas activas filtran `WHERE deleted_at IS NULL` (cubierto por índices parciales).
- **Auditoría Histórica:** Los cambios críticos sobre entidades, relaciones y casos registran un snapshot delta en `audit.audit_events`, permitiendo reconstruir el estado de una investigación en una fecha pasada.

---

## 5. Retención, Archivado y Cumplimiento de Privacidad (`ADR-014` / `Q-07`)

De acuerdo con la clasificación aprobada (**confidencial empresarial / PII restringido**), el procesamiento se realiza en local por defecto y queda prohibido enviar fragmentos sensibles a APIs externas sin anonimización o aprobación explícita:

| Categoría de Dato | Política Propuesta Inicial | Tratamiento de Privacidad (PII) |
| :--- | :--- | :--- |
| **Documentos y Evidencias Activas** | Retención activa mientras pertenezcan a casos abiertos o vigencia legal. | Clasificación explícita (`classification_level`); prohibido enviar datos `confidential`/`restricted` a APIs externas sin aprobación explícita. |
| **Casos Cerrados** | Archivado lógico tras N días de cierre (solo lectura). | Mantiene control ABAC original. |
| **Bitácora de Auditoría y Trazas de IA** | Retención `append-only` mínima de 12 meses (ajustable por normativa). | Sin volcar contenido completo de documentos sensibles ni credenciales en texto plano; usar referencias por ID y hashes. |
| **Derecho de Supresión / Purga Física** | Proceso administrativo auditado (doble aprobación) que elimina archivo binario, chunks, embeddings y anonimiza PII en entidades manteniendo integridad de auditoría. | Requiere verificación de purga también en respaldos al rotar su ventana de retención. |
