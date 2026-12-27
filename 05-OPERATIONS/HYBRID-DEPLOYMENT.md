# AUREVION — Estrategia de Despliegue Híbrido y Costes (Hybrid Deployment)

**Versión:** 1.1  
**Fecha:** 27 de diciembre de 2026  
**Estado:** `APROBADO` (Gate 4 superado el 27/12/2026 — VPS/Linux + Docker Compose)  
**Documentos relacionados:** [`DEPLOYMENT-ARCHITECTURE.md`](../03-ARCHITECTURE/DEPLOYMENT-ARCHITECTURE.md) | [`AI-ARCHITECTURE.md`](../03-ARCHITECTURE/AI-ARCHITECTURE.md) | [`OPEN-QUESTIONS.md`](../00-FOUNDATION/OPEN-QUESTIONS.md)

---

## 1. Objetivo de la Estrategia Híbrida (`ADR-001` / `ADR-012`)

Permitir que AUREVION opere con **coste de infraestructura \$0 en fase local** y escale gradualmente hacia un entorno híbrido o nube solo cuando el valor de negocio y los requisitos de colaboración, disponibilidad o volumen lo justifiquen, **evitando *vendor lock-in* y costes fijos prematuros**.

---

## 2. Matriz de Decisión: Qué Corre en Local vs. Qué Corre en Nube

| Carga / Componente | Mantener en Local / On-Premise | Mover a Nube / VPS Híbrido | Criterio Disparador |
| :--- | :--- | :--- | :--- |
| **Datos `restricted` / PII crítica** | **Preferente** (control físico y soberanía total) | Solo con cifrado dedicado, acuerdo normativo y aprobación (`Q-07`) | Requisitos de cumplimiento y privacidad. |
| **PostgreSQL 17 + `pgvector`** | Piloto monopuesto / 1–5 usuarios (≤ `100k` fragmentos) | Colaboración multiusuario 24/7, > `10` usuarios concurrentes o RPO ≤ `15 min` (WAL/PITR) | Disponibilidad continua y concurrencia (`RNF-006`). |
| **Web UI + API Modular** | Desarrollo y demos privadas (`127.0.0.1`) | Acceso remoto de equipo corporativo bajo TLS 1.3 + OIDC | Necesidad de acceso multi-ubicación. |
| **Embeddings (`768` dim.)** | Local en CPU o `RTX 5070` (tras `BENCH-008`, coste \$0) | API externa o worker cloud solo para cargas masivas puntuales | Volumen de ingestión y sensibilidad del texto. |
| **Inferencia LLM (Agentes)** | Modelos locales en `RTX 5070` (≤ `8 GiB VRAM`) para datos confidenciales | APIs externas con *circuit breaker* de presupuesto para razonamiento complejo en datos permitidos | Balance privacidad vs. calidad de razonamiento vs. coste (`Q-06`). |

---

## 3. Escenarios Referenciales de Coste (`ADR-012` / `Q-08` — Opción A Aprobada para V2)

> **Regla de costes (Sec. 8.3 Maestro):** Ningún servicio de pago se contratará ni activará sin aprobación explícita del propietario. Las cifras siguientes son órdenes de magnitud referenciales para planificación.

| Nivel de Despliegue | Infraestructura Tipo | Coste Mensual Estimado (Infraestructura) | Coste IA Estimado | Caso de Uso |
| :--- | :--- | :--- | :--- | :--- |
| **Nivel 0 — Local-First (MVP Actual)** | Equipo local (`i5-12400`, `32 GB`, `RTX 5070`, `D:`) | **\$0 / mes** | **\$0** *(local)* o tope bajo controlado en API (`Q-06`) | Desarrollo, validación funcional y piloto individual. |
| **Nivel 1 — VPS Open-Source Único** | 1 servidor Linux dedicado/VPS (`4 vCPU`, `16 GB RAM`, SSD NVMe) con Docker Compose + Caddy TLS + backup S3 | ~\$25 – \$60 / mes | Según consumo controlado con tope mensual | Piloto empresarial pequeño (`5–20` usuarios) sin *vendor lock-in*. |
| **Nivel 2 — Nube Híbrida Gestionada** | PostgreSQL 17 gestionado (`pgvector` + PITR) + contenedor API/Web + Object Storage S3 + nodo local opcional | ~\$120 – \$350 / mes | Híbrido (local para confidencial + API controlada) | Operación productiva multiárea con SLA formal. |

---

## 4. Criterios de Portabilidad Obligatorios

Para garantizar transición limpia entre Nivel 0, Nivel 1 y Nivel 2:
1. Usar únicamente capacidades estándar de **PostgreSQL 17 + `pgvector`** (evitar extensiones propietarias exclusivas de una sola nube).
2. Acceder al almacenamiento de documentos mediante una interfaz `StorageAdapter` (implementación `LocalFilesystem` en `D:` e implementación `S3Compatible` para nube/MinIO).
3. Empaquetar toda la aplicación en imágenes Docker OCI estándar configurables 100 % por variables de entorno.
