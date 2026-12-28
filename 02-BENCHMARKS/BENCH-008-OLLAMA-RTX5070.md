# AUREVION — BENCH-008: Validación de Inferencia y Embeddings Locales con Ollama en RTX 5070

**Versión:** 1.0  
**Fecha de ejecución:** 28 de diciembre de 2026  
**Estado:** `COMPLETED`  
**Hardware:** `NVIDIA GeForce RTX 5070` (`12 227 MiB` VRAM, driver `621.47`, límite `250 W`), `Intel Core i5-12400`, `32 GB DDR4-3200`  
**Runtime evaluado:** `Ollama 0.40.26` (`http://127.0.0.1:11434`)  
**Documentos relacionados:** [`BENCHMARK-INDEX.md`](./BENCHMARK-INDEX.md) | [`HARDWARE-INVENTORY.md`](./HARDWARE-INVENTORY.md) | [`AI-ARCHITECTURE.md`](../03-ARCHITECTURE/AI-ARCHITECTURE.md)

---

## 1. Objetivo de la Prueba

Validar empíricamente la capacidad de la GPU local (`RTX 5070`) para ejecutar de forma simultánea el modelo de **embeddings multilingües (`768` dimensiones)** y el modelo **LLM local para síntesis KYC**, verificando latencia (*cold start* vs. *warm start*), rendimiento en tokens/segundo, consumo de VRAM y temperatura bajo la política de recursos del proyecto (`≤ 70 %` sostenido / `75 %` corte preventivo y techo `≤ 8 GiB` VRAM operativa para modelos).

---

## 2. Resultados Medidos (Hechos Empíricos)

### 2.1 Línea Base y Post-Carga Simultánea de GPU

| Momento de Medición | Temperatura GPU | Utilización GPU | VRAM Usada / Total | % VRAM Total | Estado frente a Política (≤ 70 %) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline (Pre-carga)** | `47.43 °C` | `8 %` | `1 862 / 12 227 MiB` | `15.2 %` | Holgado |
| **Post-carga simultánea (`nomic-embed-text` + `llama3.1:8b`)** | **`58.55 °C`** | — | **`7 355 / 12 227 MiB`** | **`60.1 %`** | **CUMPLE (`< 70 %` y `< 8 GiB` totales)** |

### 2.2 Métricas por Modelo

| Modelo | Disco | VRAM en GPU | Offload / Contexto | Cold Start | Warm Start | Throughput / Salida |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`nomic-embed-text:latest`** | `274 MB` | `323 MB` | `100 % GPU` / ctx `2048` | `44 556 ms` | **`18 ms`** | **`768` dimensiones** |
| **`llama3.1:8b`** | `4.9 GB` | `5.3 GB` | `100 % GPU` / ctx `4096` | `93 575 ms` (`17 tok/s`) | **`1 642 ms`** | `180` tokens (**`111.45 tok/s`**) |

---

## 3. Análisis Técnico: Cold Start vs. Warm Start

1. **Impacto del *Cold Start*:** La primera carga de pesos desde disco hacia VRAM tomó `44.56 s` para `nomic-embed-text` y `93.58 s` para `llama3.1:8b`. Un timeout HTTP agresivo (`20 s`) provocaría fallos `503` falsos durante el primer arranque.
   - **Acción arquitectónica aplicada en Fase 7:** Configurar `AUREVION_OLLAMA_TIMEOUT_SECONDS=120.0` y `AUREVION_OLLAMA_KEEP_ALIVE=10m` para absorber el *cold start* inicial y mantener ambos modelos residentes en VRAM durante sesiones analíticas activas.
2. **Rendimiento en *Warm Start*:** Con ambos modelos cargados simultáneamente en VRAM (`100 % GPU`), la generación de embeddings cae a **`18 ms`** y la síntesis KYC de `180` tokens con `llama3.1:8b` tarda **`1.64 s`** (`111.45 tok/s`), completamente viable para operación interactiva local.
3. **Margen Térmico y de Memoria:** El consumo combinado de ambos modelos (`~5.6 GB` de pesos/KV-cache más overhead de Windows/desktop) llegó a **`7 355 MiB` (`60.1 %` de `12 227 MiB`)** y **`58.55 °C`**, manteniendo casi `4.9 GiB` de margen libre y respetando estrictamente la política `≤ 70 %` / `75 %`.

---

## 4. Conclusión de Viabilidad

`BENCH-008` queda **APROBADO** para operación *local-first* en la estación de trabajo con `RTX 5070`:
- **Coste de inferencia y embeddings local:** **\$0**.
- **Privacidad (`ADR-014`):** `100 %` local (`is_local=True`); los datos confidenciales/PII nunca abandonan el equipo.
- **Integración:** Habilitada mediante `OllamaEmbeddingProvider` (`/api/embed`, `768` dim.) y `OllamaLLMProvider` (`/api/generate`, JSON estructurado) seleccionables por variables de entorno (`AUREVION_EMBEDDING_PROVIDER=ollama`, `AUREVION_LLM_PROVIDER=ollama`), manteniendo `deterministic` como valor por defecto para CI y pruebas unitarias offline.
