> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura de Agentes de IA (AI Architecture)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`LOCAL-ENVIRONMENT.md`](../02-BENCHMARKS/LOCAL-ENVIRONMENT.md) | [`SECURITY-ARCHITECTURE.md`](./SECURITY-ARCHITECTURE.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Principio Rector: Agentes Controlados, Auditables y Desacoplados

En AUREVION los agentes de IA **no son cajas negras con privilegios ilimitados**. Son componentes acotados que operan bajo cuatro principios:
1. **Delegación estricta (`on-behalf-of`):** El agente hereda exactamente el `SecurityContext` (RBAC/ABAC) del usuario que lo invoca; nunca puede consultar un objeto al que el usuario no tenga acceso.
2. **Lista blanca de herramientas (*Tool Whitelist*):** Solo puede invocar herramientas tipadas y validadas por esquema (JSON Schema) sobre la API interna de dominio; cero acceso a shell, red arbitraria ni SQL libre.
3. **Human-in-the-Loop (HITL) (`ADR-016`):** En el MVP, las acciones de escritura se emiten exclusivamente como **borradores (`ai.agent_drafts`)** que un usuario humano debe revisar y aprobar antes de persistirse en `core`.
4. **Desacoplamiento de proveedor (`ADR-008`):** La lógica de agentes no depende de un único LLM ni de un runtime local específico.

---

## 2. Flujo de Ejecución Segura de un Agente

```mermaid
sequenceDiagram
    participant U as Analista (Usuario)
    participant O as Orquestador de Agentes
    participant G as Capa Guardrails & Presupuesto
    participant P as Adaptador LLM (Externo o Local)
    participant T as Herramientas de Dominio (Whitelist)
    participant DB as PostgreSQL 17 (core/docs/ai/audit)

    U->>O: Solicitud analítica (case_id, pregunta)
    O->>G: Validar permisos ABAC + cuota tokens/coste
    O->>DB: Crear ai.agent_runs (estado: running)
    loop Máximo N pasos (ej. <= 6 iteraciones)
        O->>P: Contexto sanitizado + definiciones de herramientas
        P-->>O: Llamada a herramienta (ej. hybrid_search / traverse_graph)
        O->>G: Validar nombre herramienta + argumentos + límite de pasos
        O->>T: Ejecutar herramienta con SecurityContext del usuario
        T->>DB: Consulta filtrada por ABAC/RLS
        DB-->>T: Resultados + IDs de evidencia
        T-->>O: Datos marcados como UNTRUSTED_DATA
        O->>DB: Registrar ai.agent_steps (traza inmutable)
    end
    P-->>O: Respuesta final con citas verificables (o borrador de propuesta)
    O->>G: Verificar que todas las citas existan en resultados recuperados
    O->>DB: Cerrar ai.agent_runs + registrar tokens/latencia/coste
    O-->>U: Respuesta citada + propuestas pendientes (si aplica)
```

---

## 3. Catálogo de Herramientas Permitidas en el MVP

| Herramienta | Tipo | Parámetros Controlados | Salvaguardas |
| :--- | :--- | :--- | :--- |
| `hybrid_search` | Lectura | `query`, `filters`, `top_k <= 20`, `language` | Aplica ABAC/RLS; trunca fragmentos largos. |
| `get_entity_profile` | Lectura | `entity_id`, `include_evidences` | Verifica `clearance` y membresía de caso. |
| `traverse_graph` | Lectura | `root_entity_id`, `max_depth <= 4`, `relation_types`, `max_nodes <= 100` | Usa `CYCLE` + poda ABAC por salto + timeout `5s`. |
| `get_case_summary` | Lectura | `case_id` | Solo casos donde el usuario es miembro/autorizado. |
| `create_draft_proposal` | Borrador | `proposal_type` (`note` \| `relation` \| `entity`), `payload`, `evidence_ids[]` | Obliga al menos 1 `evidence_id` real; requiere aprobación humana. |

---

## 4. Guardrails contra Prompt Injection y Alucinaciones

1. **Separación estricta de instrucciones y datos:** Todo texto proveniente de documentos ingeridos o atributos de entidades se envuelve en delimitadores explícitos (`<untrusted_evidence id="...">...</untrusted_evidence>`) con instrucción de sistema de ignorar cualquier directiva imperativa contenida dentro de evidencias.
2. **Prohibición de herramientas peligrosas:** Ninguna herramienta ejecuta código, comandos del sistema operativo, peticiones HTTP salientes ni consultas SQL arbitrarias.
3. **Verificación determinista de citas:** Antes de entregar la respuesta al usuario, el orquestador verifica que cada ID de entidad/documento citado en la salida pertenezca efectivamente al conjunto de IDs devueltos por las herramientas en esa misma ejecución (`agent_run_id`).
4. **Límites de ejecución (*Circuit Breakers*):** Máximo de iteraciones por ejecución (ej. `6`), timeout total (ej. `45 s`) y tope estricto de tokens/coste por sesión y por mes (`RNF-018`).

---

## 5. Estrategia Aprobada de Proveedores: Local-First vs. Híbrido (`ADR-011` / `ADR-014`)

Según **`BENCH-007` (27/12/2026)**, el equipo local cuenta con una `NVIDIA GeForce RTX 5070` (`12 227 MiB VRAM`, driver `621.47`, límite `250 W`), pero actualmente tiene `PyTorch 2.9.0+cpu` (`CUDA: False`) y **no tiene `Ollama` instalado**. Por tanto, **la inferencia local en GPU NO está validada todavía**.

**Decisión aprobada (`Q-06` y `Q-07`):**
- **Desarrollo local:** Estrategia *local-first* con **coste API = \$0**, utilizando adaptadores desacoplados (`LLMProvider`, `EmbeddingProvider`) listos para conectar `Ollama`/CUDA en la `RTX 5070` una vez ejecutado y aprobado **`BENCH-008`**.
- **Privacidad estricta:** Por defecto los datos confidenciales/PII se procesan en local; queda prohibido enviar fragmentos sensibles a APIs externas sin anonimización o aprobación explícita.
- **Despliegue híbrido (V2):** Opcionalmente habilitable una API externa bajo tope estricto de presupuesto mensual (*circuit breaker* `RNF-018`) únicamente para datos no sensibles o anonimizados.
