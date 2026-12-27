> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Visión General del Sistema (System Overview)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`LOGICAL-ARCHITECTURE.md`](./LOGICAL-ARCHITECTURE.md) | [`DATA-ARCHITECTURE.md`](./DATA-ARCHITECTURE.md) | [`AI-ARCHITECTURE.md`](./AI-ARCHITECTURE.md) | [`SECURITY-ARCHITECTURE.md`](./SECURITY-ARCHITECTURE.md)

---

## 1. Propósito Arquitectónico

AUREVION se diseña como una **plataforma analítica modular, local-first y preparada para despliegue híbrido**, centrada en un único núcleo transaccional-analítico (**PostgreSQL 17 + `pgvector`**) y una capa desacoplada de **agentes de IA controlados**. Su arquitectura busca maximizar valor empresarial con la mínima complejidad operativa necesaria, respetando el presupuesto de recursos del equipo local (≤ 70 % sostenido / 75 % corte preventivo).

---

## 2. Diagrama de Contexto del Sistema (C4 — Nivel 1)

```mermaid
flowchart TB
    AN["Analista / Investigador\n(ACT-03)"]
    DS["Curador de Datos\n(ACT-02)"]
    RV["Revisor / Auditor\n(ACT-04 / ACT-05)"]
    AD["Administrador\n(ACT-01)"]

    subgraph SYS["AUREVION Platform (Local-First / Híbrido)"]
        APP["Aplicación Web + API Modular\n(Ontología, Búsqueda Híbrida,\nGrafos, Casos, Agentes IA)"]
        DB[("PostgreSQL 17 + pgvector\nRelacional, JSONB, FTS, Grafos, Vectores")]
        OBJ[("Almacenamiento de Archivos\nLocal en D: / S3-compatible")]
    end

    SRC["Fuentes de Datos Empresariales\n(CSV, JSON, PDF, Docs)"]
    LLM_EXT["Proveedor IA Externo (Opcional)\nAPI con control de costes y privacidad"]
    LLM_LOC["Runtime IA Local RTX 5070 (Futuro)\nOllama / PyTorch CUDA — Pendiente BENCH-008"]

    AN --> APP
    DS --> APP
    RV --> APP
    AD --> APP
    SRC --> DS
    APP --> DB
    APP --> OBJ
    APP -. "Adaptador desacoplado\n(Solo híbrido con tope y sin PII)" .-> LLM_EXT
    APP -. "Local-first ($0 API)\nRTX 5070 tras BENCH-008" .-> LLM_LOC
```

---

## 3. Pilares Arquitectónicos Derivados de la Evidencia

1. **Núcleo de Datos Unificado (`ADR-004`):** PostgreSQL 17 + `pgvector` cubre relacional, `JSONB`+GIN, FTS bilingüe, grafos cíclicos (`CYCLE`) y vectores `768` dim. con latencias sub-milisegundo a ~1.4 ms P95 en pruebas de laboratorio (`02-BENCHMARKS/`).
2. **Monolito Modular (`ADR-006`):** Reduce overhead de memoria y red en entorno local (WSL2) manteniendo fronteras claras para escalar a servicios independientes solo cuando la demanda real lo exija.
3. **IA Segura y Desacoplada (`ADR-008`):** Los agentes actúan delegados en un usuario, con lista blanca de herramientas, citas obligatorias y adaptadores intercambiables (API externa controlada o GPU local futura tras `BENCH-008`).
4. **Portabilidad sin *Vendor Lock-In*:** Contenedores OCI estándar, PostgreSQL estándar y almacenamiento compatible con sistema de archivos local o S3.

---

## 4. Mapa de Documentos de Arquitectura (`03-ARCHITECTURE/`)

| Documento | Foco Principal |
| :--- | :--- |
| [`LOGICAL-ARCHITECTURE.md`](./LOGICAL-ARCHITECTURE.md) | Monolito modular, capas, módulos de dominio y contratos de API. |
| [`DATA-ARCHITECTURE.md`](./DATA-ARCHITECTURE.md) | Configuración de PostgreSQL 17 + `pgvector`, dimensionamiento de RAM/CPU y migraciones. |
| [`AI-ARCHITECTURE.md`](./AI-ARCHITECTURE.md) | Orquestador de agentes, *tool-calling* auditable, *guardrails* y proveedores IA. |
| [`SECURITY-ARCHITECTURE.md`](./SECURITY-ARCHITECTURE.md) | Modelo de amenazas, RBAC/ABAC, aislamiento local, secretos y auditoría inmutable. |
| [`DEPLOYMENT-ARCHITECTURE.md`](./DEPLOYMENT-ARCHITECTURE.md) | Topología Docker/WSL2 en `D:` y transición a despliegue híbrido. |
| [`OBSERVABILITY.md`](./OBSERVABILITY.md) | Logs estructurados, métricas de BD/app, trazas de agentes y alertas de recursos. |
