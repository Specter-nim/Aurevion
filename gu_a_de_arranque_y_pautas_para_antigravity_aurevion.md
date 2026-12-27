# AUREVION — Guía de Traspaso, Prompt Inicial y Pautas para Antigravity

**Fecha:** 27 de diciembre de 2026  
**Documentos fuente obligatorios:**  
1. `AUREVION_CONTEXTO_Y_BENCHMARKS_2026-12-23.md`  
2. `AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md`  

**Propósito:** Servir como manual de arranque para **Antigravity** y como lista de control para el propietario del proyecto, asegurando que la transición de la fase de *benchmarks* a la fase de *estructuración y arquitectura* mantenga el rigor técnico, la seguridad local y la disciplina documental.

---

## 1. Prompt maestro para iniciar en Antigravity

Copia y pega el siguiente bloque directamente en **Antigravity** una vez cargados los dos documentos fuente:

```text
Actúa como Arquitecto de Software Principal y Líder Técnico del proyecto AUREVION.

Lee íntegramente los dos documentos adjuntos que constituyen la única fuente de verdad del proyecto:
1. AUREVION_CONTEXTO_Y_BENCHMARKS_2026-12-23.md
2. AUREVION_ADDENDUM_BENCHMARKS_2026-12-27.md

Antes de proponer o ejecutar cualquier acción, asume estas reglas no negociables (Sección 26 del documento maestro):
- NO inicies el desarrollo de código de aplicación todavía. Estamos en transición de fase de benchmarks a estructuración de requisitos y arquitectura.
- NO borres, limpies ni modifiques contenedores, imágenes o volúmenes históricos de Docker.
- NO ejecutes comandos destructivos ni automatices `git commit` o `git push` sin aprobación explícita.
- NO introduzcas servicios de pago ni arquitecturas sobre-dimensionadas; prioriza herramientas gratuitas, escalables y enfoque local-first con proyección a despliegue híbrido.
- Separa estrictamente hechos medidos en benchmarks, hipótesis de diseño y decisiones pendientes de aprobación.
- Respeta la política de recursos del equipo local (Intel Core i5-12400, 32 GB RAM, RTX 5070 12 GB, Docker en D:): objetivo máximo sostenido de 70 % e intervención preventiva al 75 %.

TU PRIMERA MISIÓN (Fase de Estructuración Documental):
1. Crea la estructura documental modular propuesta en la Sección 25.1:
   - 00-FOUNDATION/
   - 01-REQUIREMENTS/
   - 02-BENCHMARKS/
   - 03-ARCHITECTURE/
   - 04-DATA/
   - 05-OPERATIONS/
   - 06-IMPLEMENTATION-PLAN/
2. Pobla completamente la carpeta `02-BENCHMARKS/` consolidando los resultados validados del documento maestro y del anexo del 27/12/2026 (corrigiendo las discrepancias ya auditadas: hardware exacto, tasa de BENCH-005B V2, selectividad 1 % de BENCH-005C1, 121 nodos en BENCH-005C2 V2, causa de la incidencia 052954, resultados de HNSW vs IVFFlat en 128 y 768 dimensiones, grafos con CYCLE, FTS combinado, concurrencia pgbench y estado de IA local/GPU).
3. Redacta los borradores iniciales de:
   - `00-FOUNDATION/PROJECT-CHARTER.md`
   - `00-FOUNDATION/VISION-AND-SCOPE.md`
   - `00-FOUNDATION/DECISION-LOG.md` (registrando solo las decisiones ya confirmadas y marcando como "Pendiente" lo que requiere aprobación).
4. Prepara un cuestionario técnico breve y estructurado para cerrar `01-REQUIREMENTS/` (requisitos funcionales, no funcionales, actores/roles y casos de uso empresariales iniciales) antes de pasar a diseñar `03-ARCHITECTURE/`.

Empieza confirmando que comprendes las restricciones y presentando el plan exacto de creación de los archivos de `00-FOUNDATION/` y `02-BENCHMARKS/` para mi aprobación.
```

---

## 2. Recomendaciones técnicas basadas en la evidencia real

Estas pautas derivan directamente de las pruebas ejecutadas y deben guiar las decisiones de arquitectura en Antigravity:

### 2.1 Persistencia unificada (PostgreSQL 17 + `pgvector`)
* **Evitar proliferación temprana de bases de datos:** PostgreSQL 17 demostró resolver en un mismo motor documentos JSONB (GIN), búsqueda textual bilingüe con filtros (`P95 < 0.71 ms`), grafos con detección nativa de ciclos `CYCLE` (`P95 = 1.39 ms` en 4 saltos) y búsqueda vectorial en 768 dimensiones (`P95 ~ 0.60 ms` con `100 %` de recall).
* **Regla de arquitectura mínima:** Mantener PostgreSQL 17 + `pgvector` como núcleo único de datos para el MVP/V1. Solo introducir motores especializados (grafos dedicados o buscadores externos) si un requisito aprobado demuestra que supera los límites medidos.

### 2.2 Estrategia vectorial (`HNSW` vs. `IVFFlat`)
* **Dimensionalidad de diseño:** Diseñar los esquemas y presupuestos de almacenamiento pensando en **768 dimensiones** (o superior), donde 5 000 vectores + índice ocupan `40 MB`.
* **Selección de índice:**
  * Usar **HNSW** (`m = 16, ef_construction = 64, ef_search = 40–80`) para tablas con inserciones continuas y alta precisión sin re-entrenamiento frecuente.
  * Considerar **IVFFlat** solo para lotes estáticos donde el tiempo de reconstrucción rápida (`0.30 s` frente a `2.01 s` en HNSW) sea prioritario.
* **Definir umbral de recall:** Antes de cerrar `04-DATA/SEARCH-STRATEGY.md`, fijar un objetivo formal de `Recall@10` mínimo aceptable por dominio de negocio.

### 2.3 Dimensionamiento de contenedores y concurrencia
* **Alineación de memoria:** Mantener `effective_cache_size` coherente con el límite real del contenedor (p. ej., `512 MB` para un contenedor de `768 MiB`, o escalar proporcionalmente si se amplía la cuota).
* **Cuota de CPU y latencia de cola (`CFS throttling`):** Los benchmarks confirmaron que el límite de `0.5 CPU` provoca picos aislados de `45–51 ms` y satura escrituras concurrentes entre 4 y 8 clientes (`890.8 TPS` → `811.8 TPS`, duplicando la latencia media). Para desarrollo integrado de servicios, evaluar en `05-OPERATIONS/RESOURCE-BUDGETS.md` subir el presupuesto del contenedor a `1.0–1.5 CPU` (siempre respetando el límite global de WSL2 y el techo del 70 % del host).

### 2.4 Estrategia de IA y GPU local (`RTX 5070`)
* **Estado actual:** La GPU (`12 227 MiB` VRAM, límite `250 W`) está sana, pero actualmente el equipo tiene `PyTorch 2.9.0+cpu` (`CUDA: False`) y no tiene `Ollama` instalado.
* **Decisión de arquitectura:** Diseñar la capa de agentes de IA (`03-ARCHITECTURE/AI-ARCHITECTURE.md`) con un **adaptador desacoplado de proveedores** (interfaz común para modelos locales y remotos). Así podrás:
  1. Validar la arquitectura lógica sin depender de instalar runtimes pesados hoy.
  2. Habilitar inferencia/embeddings locales en la RTX 5070 (vía Ollama o PyTorch CUDA) o conectar APIs externas controlando costes cuando se apruebe el diseño.

---

## 3. Pautas de trabajo y gobierno con Antigravity

Para mantener el control del proyecto y evitar que el agente se desvíe o genere código prematuro:

1. **Trabajar por compuertas de aprobación (Gates):**
   * **Gate 1:** Aprobar `00-FOUNDATION/` y `02-BENCHMARKS/`.
   * **Gate 2:** Aprobar `01-REQUIREMENTS/` (requisitos funcionales, no funcionales y matriz de trazabilidad).
   * **Gate 3:** Aprobar `03-ARCHITECTURE/` y `04-DATA/` (modelo de entidades/relaciones, seguridad, permisos y estrategia de agentes).
   * **Gate 4:** Aprobar `05-OPERATIONS/` y `06-IMPLEMENTATION-PLAN/` (hitos, stack final y criterios de aceptación).
   * **Solo después del Gate 4** iniciar el repositorio de código fuente.
2. **Modularidad estricta:** Exigir documentos cortos, enfocados y fáciles de auditar en lugar de un único archivo monolítico.
3. **Idioma profesional:** Mantener consistencia terminológica (español técnico para documentación operativa/requisitos e inglés profesional donde corresponda para estándares de arquitectura o contratos técnicos).
4. **Higiene de entorno local:**
   * Todo dato nuevo de proyecto y Docker debe vivir en la unidad `D:`.
   * Mantener los servicios locales apagados cuando no se estén usando.
   * Nunca exponer puertos locales a Internet ni incluir credenciales, tokens o claves en archivos del proyecto.

---

## 4. Checklist rápido antes de dar luz verde al código

- [ ] `02-BENCHMARKS/` refleja todos los resultados corregidos hasta el 27/12/2026.
- [ ] Los casos de uso empresariales iniciales de Aurevion están acotados en `01-REQUIREMENTS/`.
- [ ] El modelo central de entidades, relaciones y permisos está definido en `04-DATA/`.
- [ ] El presupuesto de recursos (CPU, RAM, disco en `D:` y VRAM) está documentado en `05-OPERATIONS/`.
- [ ] La estrategia de agentes de IA define claramente qué ocurre en local y qué ocurre en nube/híbrido, con estimación de coste.
- [ ] La arquitectura fue revisada y aprobada explícitamente por ti.