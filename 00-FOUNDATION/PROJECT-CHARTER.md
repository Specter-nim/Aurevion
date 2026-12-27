# AUREVION — Project Charter (Acta de Constitución del Proyecto)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 1 superado el 27/12/2026)  
**Documentos relacionados:** [`VISION-AND-SCOPE.md`](./VISION-AND-SCOPE.md) | [`DECISION-LOG.md`](./DECISION-LOG.md) | [`OPEN-QUESTIONS.md`](./OPEN-QUESTIONS.md)

---

## 1. Propósito del Proyecto

**AUREVION** es una plataforma de software orientada a producto, de enfoque multiuso/multiárea y sector inicial **empresarial/negocios**, diseñada para integrar información heterogénea, modelar **entidades y relaciones (ontología operativa)**, ofrecer **búsqueda híbrida** (textual, semántica y estructurada) y ejecutar **agentes de inteligencia artificial controlados y auditables** que asistan en procesos de análisis, investigación y toma de decisiones.

AUREVION se inspira conceptualmente en plataformas de inteligencia operativa como **Palantir Gotham** en cuanto a la unificación de datos en torno a objetos, enlaces, evidencias y trazabilidad analítica. Esta inspiración es estrictamente conceptual: AUREVION **no replica** arquitectura propietaria, código, interfaces ni modelos de licenciamiento de terceros.

---

## 2. Clasificación Epistémica del Documento

En cumplimiento de la regla de rigor técnico del proyecto (Sección 26 del documento maestro), toda la documentación de AUREVION separa estrictamente:

| Categoría | Definición | Tratamiento |
| :--- | :--- | :--- |
| **Hecho Medido** | Evidencia empírica obtenida en benchmarks locales ejecutados y auditados (`BENCH-005B` a `BENCH-007`). | Se cita con cifras exactas, contexto de hardware/cuotas y nunca se extrapola como garantía de producción. |
| **Hipótesis Técnica** | Propuesta de diseño derivada de la evidencia local y documentación oficial que requiere validación futura. | Debe validarse con pruebas de carga, seguridad o prototipos controlados antes de producción. |
| **Decisión Cerrada / Pendiente** | Elección de negocio, alcance, stack, presupuesto o arquitectura. | Todas las decisiones `Q-01` a `Q-14` fueron cerradas en [`OPEN-QUESTIONS.md`](./OPEN-QUESTIONS.md) y formalizadas en [`DECISION-LOG.md`](./DECISION-LOG.md). |

---

## 3. Decisiones de Concepto Registradas (Hechos de Gobierno)

Las siguientes directrices han sido establecidas por el propietario del proyecto y rigen toda la fase de diseño:

| Dimensión | Directriz Aprobada |
| :--- | :--- |
| **Naturaleza** | Producto de software (no proyecto desechable ni consultoría puntual). |
| **Enfoque** | Multiuso / multiárea con núcleo extensible. |
| **Sector inicial** | Empresarial / negocios. |
| **Entorno de experimentación** | *Local-first* (desarrollo y validación en estación de trabajo local). |
| **Despliegue objetivo** | Híbrido (local + nube bajo criterios de coste, privacidad y escalabilidad). |
| **Capacidades inteligentes** | Agentes de IA con herramientas controladas y auditoría completa. |
| **Estrategia de herramientas** | Priorizar opciones gratuitas, open-source y escalables; cero servicios de pago sin evaluación de coste y aprobación explícita. |
| **Documentación** | Técnica, modular por áreas, en español profesional con terminología técnica estándar en inglés. |
| **Regla de inicio de código** | Prohibido iniciar desarrollo de aplicación hasta cerrar y aprobar requisitos, modelo de datos y arquitectura (Gate 4). |

---

## 4. Principios de Diseño No Negociables

1. **Arquitectura Mínima Basada en Evidencia:** No introducir motores especializados (bases de grafos dedicadas, buscadores externos como Elasticsearch/OpenSearch o bases vectoriales independientes) mientras **PostgreSQL 17 + `pgvector`** cubra los requisitos aprobados dentro de los márgenes medidos.
2. **Estabilidad y Presupuesto de Recursos del Host:** Toda operación local debe respetar el límite de utilización sostenida **≤ 70 %** e intervención preventiva al **75 %** sobre el equipo host (`Intel Core i5-12400`, `32 GB RAM`, `RTX 5070 12 GB`, unidad `D:`).
3. **Privacidad y Aislamiento Local:** El equipo local permanece privado; prohibido abrir puertos de administración a Internet, exponer servidores MCP sin autenticación o convertir salidas externas/documentos en instrucciones ejecutables sin revisión.
4. **Cero Extrapolación Falsa:** Los benchmarks locales de laboratorio (ejecutados en un contenedor restringido de `0.5 CPU` y `768 MiB RAM`) demuestran viabilidad funcional y tendencias técnicas, **no** SLA de producción.
5. **Trazabilidad Completa:** Cada requisito debe vincularse a evidencia empírica, componentes de arquitectura y criterios de aceptación verificables.
6. **Preservación de Entorno Histórico:** No eliminar ni alterar contenedores, imágenes o volúmenes Docker históricos no pertenecientes a AUREVION. No ejecutar operaciones Git automáticas.

---

## 5. Gobierno por Compuertas de Aprobación (Gates)

El avance hacia la implementación de código está estrictamente condicionado a la aprobación secuencial de 4 compuertas:

```mermaid
flowchart LR
    G1["Gate 1\n00-FOUNDATION\n02-BENCHMARKS"] --> G2["Gate 2\n01-REQUIREMENTS\nTrazabilidad"]
    G2 --> G3["Gate 3\n04-DATA\n03-ARCHITECTURE"]
    G3 --> G4["Gate 4\n05-OPERATIONS\n06-IMPLEMENTATION-PLAN"]
    G4 --> CODE["Inicio de Código\nFase 1 MVP"]
```

- **Gate 1 (Fundación y Evidencia):** Consolidación de objetivos, alcance, decisiones y todos los benchmarks corregidos hasta el 27/12/2026.
- **Gate 2 (Requisitos):** Aprobación de actores, roles, casos de uso empresariales iniciales, requisitos funcionales (`RF`) y no funcionales (`RNF`).
- **Gate 3 (Datos y Arquitectura):** Aprobación de la ontología de dominio, estrategia de búsqueda híbrida, seguridad, arquitectura lógica y capa de agentes de IA.
- **Gate 4 (Operación y Plan):** Aprobación de presupuestos de recursos, respaldos, estrategia híbrida, stack definitivo y criterios de aceptación.

---

## 6. Restricciones Principales

- **Presupuesto inicial:** \$0 en licencias o servicios cloud obligatorios durante desarrollo local (`ADR-001`, `ADR-011`); cualquier uso futuro de APIs externas en despliegue híbrido opera bajo tope estricto aprobado.
- **Licenciamiento (`ADR-019`):** Producto propietario/privado; evitar dependencias GPL estrictas y priorizar licencias permisivas (`MIT`, `Apache 2.0`, `BSD`). Control de Git estrictamente manual.
- **Almacenamiento local:** Todo artefacto de trabajo, datos Docker y respaldos de AUREVION deben ubicarse en la unidad `D:` (`399.9 GiB` libres medidos el 27/12/2026) para preservar el margen operativo de la unidad `C:` (`100.78 GiB` libres).
- **IA Local:** La inferencia local en GPU (`NVIDIA GeForce RTX 5070`, `12 227 MiB VRAM`) **no está validada** todavía (`PyTorch 2.9.0+cpu`, `CUDA: False`, `Ollama` no instalado según `BENCH-007`). Ningún componente del MVP puede asumir inferencia GPU local operativa sin una fase previa de validación.

---

## 7. Criterios de Éxito de la Fase de Prearquitectura y Diseño

Esta fase se considerará exitosa cuando:
1. Exista trazabilidad cerrada entre requisitos (`01-REQUIREMENTS/`), evidencia empírica (`02-BENCHMARKS/`), modelo de datos (`04-DATA/`) y arquitectura (`03-ARCHITECTURE/`).
2. Todas las preguntas críticas de [`OPEN-QUESTIONS.md`](./OPEN-QUESTIONS.md) hayan sido respondidas y registradas en [`DECISION-LOG.md`](./DECISION-LOG.md).
3. El plan de implementación (`06-IMPLEMENTATION-PLAN/`) defina fases incrementales con compuertas de calidad verificables y sin dependencias prematuras de infraestructura de pago.
