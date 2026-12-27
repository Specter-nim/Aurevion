> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura de Despliegue (Deployment Architecture)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`LOCAL-ENVIRONMENT.md`](../02-BENCHMARKS/LOCAL-ENVIRONMENT.md) | [`RESOURCE-BUDGETS.md`](../05-OPERATIONS/RESOURCE-BUDGETS.md) | [`HYBRID-DEPLOYMENT.md`](../05-OPERATIONS/HYBRID-DEPLOYMENT.md)

---

## 1. Estrategia: Local-First con Proyección Híbrida Agnóstica

AUREVION se diseña bajo una topología basada en **contenedores OCI estándar (Docker Compose)** que opera íntegramente en la estación de trabajo local durante el desarrollo y piloto inicial, y se promueve en V2 a **Docker Compose en VPS / servidor Linux + entorno local** (`ADR-012`), manteniendo compatibilidad para migración a nube pública sin *vendor lock-in*.

---

## 2. Topología Local-First (Estación de Trabajo Windows + WSL2 en Unidad `D:`)

```mermaid
flowchart TB
    subgraph HOST["Host Local: Windows (i5-12400 | 32 GB RAM | RTX 5070)"]
        subgraph WSL["WSL2 + Docker Desktop (Discos VHDX en D:\\Development\\Docker\\)"]
            subgraph NET["Red Privada Docker: aurevion-net (Solo bind 127.0.0.1)"]
                FE["aurevion-web\nFrontend UI\n(Solo 127.0.0.1)"]
                API["aurevion-api\nMonolito Modular\n+ Worker ligero"]
                PG[("aurevion-postgres\npgvector:1.0.0-pg17-trixie\nVolumen dedicado en D:")]
            end
        end
        VOL["Almacenamiento Proyecto en D:\nD:\\Projects\\AUREVION\\data\\ (binarios)\nD:\\Development\\Backups\\ (respaldos)"]
        GPU["RTX 5070 (12 227 MiB)\nOpcional futuro vía Ollama/CUDA\n(Pendiente BENCH-008)"]
    end

    FE --> API --> PG
    API --> VOL
    API -. "Opcional post-BENCH-008" .-> GPU
```

### Reglas Estrictas del Despliegue Local
1. **Aislamiento de recursos históricos:** AUREVION usará su propia red Docker (`aurevion-net`), prefijo de contenedores (`aurevion-*`) y volúmenes dedicados; **jamás** tocará las `20` imágenes, `34` contenedores ni `10` volúmenes históricos inventariados en `BENCH-007`.
2. **Solo `127.0.0.1`:** Ningún puerto se publica en `0.0.0.0`.
3. **Almacenamiento en `D:`:** Tanto los discos virtuales de Docker (`13.67 GiB` ya en `D:`) como los binarios ingeridos y respaldos de AUREVION residen exclusivamente en `D:` (`399.9 GiB` libres).
4. **Apagado limpio:** Los contenedores se detienen cuando no están en uso para devolver el 100 % de los recursos al host.

---

## 3. Topología Objetivo Híbrida (Evolución V2 — `ADR-012` / `Q-08`)

```mermaid
flowchart LR
    subgraph ONPREM["Nodo Local / On-Premise (Datos Sensibles)"]
        L_API["AUREVION Core / Ingestión Local"]
        L_PG[("PostgreSQL 17 + pgvector\nDatos Confidential/Restricted")]
        L_AI["Inferencia Local (Opcional GPU)"]
    end

    subgraph CLOUD["Entorno Nube / VPS Agnóstico (Colaboración y Escala)"]
        C_PROXY["Reverse Proxy TLS 1.3\n(Caddy / Nginx)"]
        C_APP["AUREVION Web + API"]
        C_PG[("PostgreSQL 17 + pgvector\nGestionado o Contenedor\n+ WAL/PITR")]
        C_OBJ[("Object Storage\nCompatible S3")]
        C_LLM["API LLM Externa\n(Solo datos autorizados)"]
    end

    C_PROXY --> C_APP --> C_PG
    C_APP --> C_OBJ
    C_APP -. "Política privacidad Q-07" .-> C_LLM
    L_API <--> |"Sincronización selectiva TLS\n(Solo metadatos/casos permitidos)"| C_APP
    L_API --> L_PG
    L_API -.-> L_AI
```

**Portabilidad garantizada:** Al evitar servicios propietarios exclusivos de un proveedor cloud (como bases de datos no estándar o funciones serverless acopladas), la misma definición de contenedores y esquemas PostgreSQL 17 corre en local, en un VPS Linux económico o en cualquier nube mayor (GCP/AWS/Azure).
