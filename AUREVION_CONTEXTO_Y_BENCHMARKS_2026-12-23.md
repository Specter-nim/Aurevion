# AUREVION

## Documento maestro de continuidad: contexto, infraestructura y benchmarks

**Fecha de consolidación:** 23 de diciembre de 2026\
**Estado del proyecto:** investigación técnica y validación de
infraestructura\
**Fase:** prearquitectura / benchmarks\
**Desarrollo del producto:** no iniciado\
**Ubicación de trabajo local:** `D:\Aurevion-Benchmarks`\
**Inspiración conceptual:** Palantir Gotham\
**Idioma de trabajo documental:** español e inglés, según el documento
técnico correspondiente

------------------------------------------------------------------------

# 1. Propósito de este documento

Este documento reúne el contexto de Aurevion, las decisiones de concepto
conocidas, la configuración del equipo y los resultados de las pruebas
ejecutadas y compartidas en la conversación.

Su finalidad es servir como punto de continuidad para futuras sesiones.
Una nueva conversación debe poder comprender:

1.  Qué es Aurevion y qué se ha decidido hasta ahora.
2.  Qué equipo y entorno local se están utilizando.
3.  Qué componentes tecnológicos se han probado.
4.  Qué resultados están respaldados por ejecuciones reales.
5.  Qué pruebas fallaron, se interrumpieron o requieren repetición.
6.  Qué restricciones de seguridad y consumo deben mantenerse.
7.  Qué falta antes de cerrar la arquitectura y comenzar a programar.

**Regla fundamental:** las pruebas de infraestructura no equivalen a una
arquitectura aprobada ni a un producto implementado. No se debe comenzar
el desarrollo de Aurevion por el simple hecho de que PostgreSQL, Docker
o pgvector hayan funcionado correctamente.

## 1.1 Criterio de evidencia

Se utilizan tres categorías:

-   **Completado:** existe una salida de ejecución que muestra el
    marcador final esperado y un estado satisfactorio.
-   **Revisión requerida:** la prueba fue interrumpida, falló una
    precondición o no alcanzó el criterio de finalización.
-   **Pendiente:** no existe todavía evidencia suficiente para declarar
    el resultado.

Los tiempos de consulta corresponden a los datasets, la configuración y
el entorno concretos de cada prueba. No deben extrapolarse directamente
a producción.

------------------------------------------------------------------------

# 2. Identidad y visión de Aurevion

Aurevion es un proyecto de producto inspirado conceptualmente en
Palantir Gotham. La intención es investigar y diseñar una plataforma
capaz de integrar información, entidades, relaciones, búsqueda y
capacidades de inteligencia artificial para apoyar procesos de análisis
y toma de decisiones.

La inspiración en Gotham es conceptual. No significa que Aurevion
replique su arquitectura interna, sus capacidades propietarias o sus
implementaciones.

## 2.1 Decisiones de concepto registradas

  -----------------------------------------------------------------------
  Dimensión                           Decisión conocida
  ----------------------------------- -----------------------------------
  Enfoque                             Multiuso / multiárea

  Naturaleza                          Producto

  Sector inicial                      Empresarial / negocios

  Despliegue objetivo                 Híbrido

  Capacidades inteligentes            Agentes de IA

  Entorno de experimentación          Desarrollo local primero

  Herramientas                        Priorizar opciones gratuitas y
                                      escalables

  Documentación                       Técnica, estructurada y dividida
                                      por áreas

  Idiomas                             Español e inglés profesional

  Desarrollo                          No comenzar hasta cerrar el diseño
                                      y las decisiones pendientes
  -----------------------------------------------------------------------

Estas decisiones constituyen la base conceptual registrada. Deben
contrastarse con el documento formal de requisitos y requerimientos
aprobados antes de convertirlas en especificaciones de arquitectura.

## 2.2 Criterio de diseño y consumo

Se ha establecido una política de utilización de recursos:

-   Objetivo de utilización sostenida: **máximo aproximado del 70 %**.
-   A partir del 70 %: revisar el comportamiento y vigilar la tendencia.
-   Al alcanzar el 75 %: intervenir preventivamente, reducir carga o
    detener la prueba según el riesgo.
-   No perseguir rendimiento a costa de comprometer la estabilidad del
    equipo.
-   Medir el consumo real antes de decidir límites, servicios o
    arquitectura.
-   Mantener margen operativo para Windows, aplicaciones habituales y
    tareas simultáneas.

Los umbrales son una política de operación del proyecto, no una
afirmación de que todos los recursos tengan idéntica capacidad o riesgo
térmico.

------------------------------------------------------------------------

# 3. Estado general del proyecto

## 3.1 Lo que sí se ha realizado

-   Preparación del entorno local de experimentación.
-   Uso de Docker Desktop y WSL2.
-   Descarga y validación de imágenes PostgreSQL y pgvector.
-   Creación y ejecución de contenedores aislados para pruebas.
-   Validación de PostgreSQL 17.12.
-   Validación de la extensión pgvector 1.0.0.
-   Confirmación de disponibilidad de los métodos HNSW e IVFFlat.
-   Pruebas de carga básica con pgbench.
-   Pruebas de almacenamiento y consultas JSONB con índices GIN.
-   Pruebas de entidades, relaciones y recorridos recursivos.
-   Pruebas de búsqueda de texto en español e inglés.
-   Pruebas de búsqueda vectorial exacta y aproximada con HNSW.
-   Muestreo de recursos de Windows, GPU y contenedores.
-   Auditoría puntual de procesos que consumen CPU y RAM.
-   Respaldo del disco virtual de datos de Docker y comparación SHA-256.

## 3.2 Lo que todavía no se ha realizado

-   No se ha iniciado la implementación del producto Aurevion.
-   No se ha cerrado una arquitectura de producción.
-   No se ha demostrado escalabilidad con cargas empresariales reales.
-   No se ha validado concurrencia alta.
-   No se ha validado un entorno distribuido.
-   No se ha realizado una prueba de recuperación ante desastres
    completa.
-   No se ha establecido una política definitiva de almacenamiento,
    retención y ciclo de vida de datos.
-   No se ha aprobado una estrategia final de embeddings, modelos de IA
    o proveedores.
-   No se ha validado el comportamiento con datasets empresariales
    representativos.
-   No se ha comparado de manera completa HNSW frente a IVFFlat a
    distintas escalas.
-   No se ha completado la evaluación de seguridad de una futura
    plataforma.

------------------------------------------------------------------------

# 4. Hardware del equipo de pruebas

Los siguientes datos proceden de la información y mediciones compartidas
durante la conversación.

  Componente          Información registrada
  ------------------- -----------------------------------------------------------
  GPU                 NVIDIA GeForce RTX 5070 ASUS TUF
  VRAM                12 GB; `nvidia-smi` muestra 12 227 MiB
  RAM                 32 GB DDR4
  Memoria             DDR4 3200
  Fuente              850 W, certificación Platinum
  Refrigeración CPU   DeepCool AIO de 360 mm
  Ventilación         Aproximadamente 7 ventiladores
  Suspensión          Se indicó uso de suspensión S3
  CPU                 Modelo exacto no consignado en los resultados disponibles

No se debe inventar el modelo de procesador, la cantidad de núcleos
físicos ni su frecuencia. Deben obtenerse en una futura ficha de
hardware.

## 4.1 GPU: muestras de referencia

Una de las mediciones compartidas:

``` text
utilization.gpu: 5 %
memory.used:     1413 MiB
memory.total:    12227 MiB
temperature.gpu: 46.67 °C
power.draw:      28.70 W
```

Otra muestra:

``` text
utilization.gpu: 6 %
memory.used:     1238 MiB
memory.total:    12227 MiB
temperature.gpu: 45.79 °C
power.draw:      29.74 W
```

Estas mediciones muestran actividad baja de GPU en esos momentos. No
representan una prueba de carga de inferencia ni un benchmark de
rendimiento de IA.

------------------------------------------------------------------------

# 5. Almacenamiento

## 5.1 Unidades

  -----------------------------------------------------------------------
  Unidad                  Capacidad     Uso registrado      Espacio libre
                         aproximada                            registrado
  -------------- ------------------ ------------------ ------------------
  C:                     475.77 GiB            78.59 %         101.87 GiB

  D:                     931.50 GiB            50.10 %         464.86 GiB
  -----------------------------------------------------------------------

Las cifras corresponden a una de las últimas muestras compartidas. En
mediciones anteriores el espacio libre de D: fue mayor, por lo que no
deben combinarse valores de fechas distintas como si fueran simultáneos.

## 5.2 Distribución de trabajo

-   Unidad principal para desarrollo y benchmarks: `D:`.
-   Carpeta de pruebas: `D:\Aurevion-Benchmarks`.
-   Ruta de desarrollo Docker registrada: `D:\Development\Docker`.
-   Ruta de swap WSL registrada: `D:\Development\WSL\swap.vhdx`.
-   Ruta de respaldo de datos Docker:
    `D:\Development\Backups\docker_data_backup.vhdx`.

## 5.3 Criterio de almacenamiento

La unidad C: tiene menos margen libre que D:. Conviene evitar que las
imágenes, capas, discos virtuales y datos de pruebas crezcan sin control
en C:.

No se ha autorizado borrar imágenes, volúmenes, contenedores antiguos ni
cachés de Docker de forma indiscriminada. Existen contenedores e
imágenes históricos que podrían corresponder a proyectos anteriores.

------------------------------------------------------------------------

# 6. Windows, WSL2 y Docker

## 6.1 WSL2

Una salida compartida mostró:

``` text
wsl -d Ubuntu -- nproc
2

wsl -d Ubuntu -- free -h
Mem: 3.8Gi total
     443Mi used
     3.1Gi free
     3.4Gi available

Swap: 1.0Gi total
      0B used
```

También se registró:

``` text
NAME     TYPE      SIZE USED PRIO
/dev/sdc partition   1G   0B   -2
```

La distribución Ubuntu estaba utilizando 2 procesadores lógicos y
aproximadamente 3.8 GiB de RAM en esa configuración observada.

## 6.2 Respaldo del disco de datos de Docker

Se compartió la siguiente operación:

-   Origen:
    `C:\Users\USER\AppData\Local\Docker\wsl\disk\docker_data.vhdx`
-   Destino: `D:\Development\Backups\docker_data_backup.vhdx`
-   Tamaño de ambos: aproximadamente 12.36 GiB.
-   Se comprobó que el respaldo no existiera antes de copiarlo.
-   Se compararon hashes SHA-256 del original y del respaldo.
-   Resultado de la comparación: `True`.

Esto demuestra que los archivos comparados tenían el mismo hash en esa
operación. No sustituye una prueba completa de restauración.

## 6.3 Docker Desktop

Versiones registradas:

  Componente             Versión
  ---------------------- -----------------
  Docker Desktop         4.45.0
  Docker Engine          28.3.3
  Docker API             1.51
  Contexto               `desktop-linux`
  Sistema del servidor   Linux/amd64
  Backend                WSL2

En una muestra de Docker:

``` text
CPUs=2
RAM_bytes=4108050432
```

Docker Desktop estaba exponiendo aproximadamente 2 CPU y 4.1 GB de
memoria al motor Linux. Esto es una limitación del entorno Docker
observado, no la capacidad física total del equipo.

## 6.4 Contenedores de Aurevion

Se registraron dos contenedores principales:

  ---------------------------------------------------------------------------
  Contenedor                  Imagen                  Función
  --------------------------- ----------------------- -----------------------
  `aurevion-bench-postgres`   `postgres:17`           Pruebas iniciales
                                                      PostgreSQL

  `aurevion-bench-pgvector`   Imagen pgvector         Pruebas vectoriales y
                                                      PostgreSQL
  ---------------------------------------------------------------------------

Estado observado en una revisión:

``` text
aurevion-bench-pgvector: Exited (0)
aurevion-bench-postgres: Exited (0)
```

Los contenedores se detenían al finalizar las pruebas. Por ello,
`docker ps` podía aparecer vacío sin significar que la instalación
estuviera rota.

## 6.5 Límites del contenedor pgvector

La inspección del contenedor devolvió:

``` text
CPU=500000000
RAM=805306368
Swap=805306368
```

Interpretación:

  Recurso                                                      Límite
  ---------------------------- --------------------------------------
  CPU                                                         0.5 CPU
  RAM                                                         768 MiB
  Memoria + swap configurado     768 MiB según `MemorySwap` informado

El límite de CPU equivale a 500 000 000 nanocpus. El límite de memoria
equivale a 805 306 368 bytes.

Estos límites son deliberadamente conservadores y sirven para observar
cómo responde PostgreSQL en un entorno restringido.

## 6.6 Imágenes descargadas

Se descargó:

``` text
pgvector/pgvector:1.0.0-pg17-trixie
```

Digest registrado:

``` text
sha256:5b07d56d9dff59b4dcfa6bb385f1870c9c4a2f30389bab4444e8d361e0739061
```

Arquitectura:

``` text
OS=linux
Architecture=amd64
```

La imagen fue descargada correctamente desde Docker Hub.

## 6.7 Estado de limpieza de Docker

Se observaron múltiples imágenes y contenedores históricos de proyectos
anteriores, la mayoría detenidos.

En una captura:

``` text
Images:       19
Containers:   33
Active:       0
Build Cache:  545.7 MB
```

Otra captura posterior mostró cifras distintas después de descargar
imágenes y ejecutar pruebas.

**No ejecutar `docker system prune -a --volumes` ni eliminar volúmenes
antiguos como medida automática.** Primero debe identificarse el
propietario y la utilidad de cada volumen, imagen y contenedor.

------------------------------------------------------------------------

# 7. PostgreSQL y pgvector: configuración validada

## 7.1 Versiones

La validación del contenedor confirmó:

``` text
PostgreSQL 17.12
Debian 17.12-1.pgdg13+1
x86_64
```

Base de datos:

``` text
aurevion_vector_bench
```

Usuario:

``` text
aurevion
```

Extensión:

``` text
vector 1.0.0
```

## 7.2 Métodos de indexación

Se verificó la disponibilidad de:

-   HNSW.
-   IVFFlat.

La consulta a `pg_am` devolvió ambos métodos.

**Importante:** que ambos métodos estén disponibles no significa que
ambos hayan sido evaluados con la misma matriz de pruebas. Los
resultados cuantitativos descritos más adelante corresponden
principalmente a HNSW y búsqueda exacta.

## 7.3 Parámetros PostgreSQL observados en el preflight

  ---------------------------------------------------------------------------------------
  Parámetro                                        Valor registrado Interpretación
  ------------------------------------ ---------------------------- ---------------------
  `shared_buffers`                            16384 bloques de 8 kB 128 MiB

  `work_mem`                                                4096 kB 4 MiB

  `maintenance_work_mem`                                   65536 kB 64 MiB

  `effective_cache_size`                     524288 bloques de 8 kB 4 GiB

  `max_connections`                                              20 20 conexiones

  `max_parallel_workers`                                          0 Sin workers paralelos

  `max_parallel_workers_per_gather`                               0 Sin paralelismo por
                                                                    gather

  `max_parallel_maintenance_workers`                              0 Sin workers paralelos
                                                                    de mantenimiento
  ---------------------------------------------------------------------------------------

En los scripts de algunos benchmarks se aplicaron parámetros de sesión
distintos, por ejemplo:

``` sql
SET statement_timeout = '60s';
SET work_mem = '4MB';
SET maintenance_work_mem = '32MB';
SET max_parallel_workers_per_gather = 0;
SET max_parallel_maintenance_workers = 0;
SET jit = off;
```

No confundir los parámetros observados globalmente en el preflight con
los parámetros particulares de cada sesión de benchmark.

------------------------------------------------------------------------

# 8. Política de seguridad y ejecución local

## 8.1 Decisión de operación

Se evaluó la posibilidad de conectar herramientas de ejecución local,
incluido OpenAI Codex CLI, con la intención de reducir el trabajo manual
en PowerShell.

El usuario decidió continuar el proceso de benchmarks mediante comandos
revisados y ejecutados localmente, en lugar de mantener una sesión de
Codex CLI activa.

Se ejecutó:

``` powershell
Get-Process -Name codex -ErrorAction SilentlyContinue
Stop-Process -Name codex -Force -ErrorAction SilentlyContinue
```

No se encontró un proceso `codex` activo en esa comprobación.

## 8.2 Privacidad

La preferencia expresada es que el equipo permanezca privado y que
ninguna persona externa pueda conectarse o inyectar instrucciones en la
máquina.

Criterios que deben conservarse:

-   No abrir puertos de administración a Internet.
-   No publicar un servidor MCP local sin autenticación y controles.
-   No habilitar acceso remoto general al equipo.
-   No instalar agentes persistentes innecesarios.
-   No compartir tokens, contraseñas, claves privadas ni credenciales.
-   Mantener las pruebas locales y aisladas.
-   Revisar cualquier script antes de ejecutarlo.
-   No permitir que una salida de terminal o un archivo de terceros se
    convierta automáticamente en una instrucción ejecutable.
-   Evitar cambios del sistema operativo que no sean necesarios para el
    benchmark.

**Estado de conexión:** esta conversación no tiene una conexión
persistente ni un canal directo de ejecución sobre PowerShell. Los
comandos y sus resultados se han compartido manualmente en el chat.

## 8.3 Costes

El usuario indicó que no desea generar gastos adicionales por
herramientas de conexión o automatización.

Por tanto:

-   Priorizar herramientas ya disponibles.
-   No asumir suscripciones nuevas.
-   No habilitar servicios de pago sin aprobación explícita.
-   No convertir una prueba local en un servicio cloud de pago.
-   Cualquier futura integración con modelos o servicios externos debe
    incluir una evaluación de coste antes de aprobarse.

## 8.4 Barreras de ejecución

Las pruebas deben respetar las siguientes reglas:

1.  No borrar datos del usuario.
2.  No eliminar volúmenes Docker históricos.
3.  No modificar configuraciones globales sin necesidad y aprobación.
4.  No modificar el registro de Windows.
5.  No cambiar políticas de seguridad.
6.  No desactivar antivirus, firewall ni protecciones del sistema.
7.  No ejecutar comandos destructivos de limpieza.
8.  Usar bases de datos y tablas temporales de benchmark cuando sea
    posible.
9.  Detener el contenedor de pruebas al terminar.
10. Guardar logs, CSV y SQL en `D:\Aurevion-Benchmarks`.
11. Verificar el estado final y el código de salida.
12. Mantener el umbral de intervención del proyecto.

------------------------------------------------------------------------

# 9. Resultados de benchmarks

## 9.1 Resumen ejecutivo

  -----------------------------------------------------------------------------
  Benchmark        Área                           Dataset Estado
  ---------------- ---------------- --------------------- ---------------------
  BENCH-005B V2    Carga                pgbench, factor 1 COMPLETED
                   transaccional                          
                   PostgreSQL                             

  BENCH-005C1      JSONB e               10 000 registros COMPLETED
                   indexación GIN                         

  BENCH-005C2 V2   Entidades y       10 000 entidades / 9 COMPLETED
                   relaciones              999 relaciones 

  BENCH-005C3      Búsqueda textual     10 000 documentos COMPLETED
                   español/inglés                         

  BENCH-005C4-B    Vectores y        5 000 vectores × 128 COMPLETED
                   búsqueda exacta            dimensiones 

  BENCH-005C4-C    Comparación               500 vectores EXECUTION_COMPLETED
  R01              exacta/HNSW                            

  BENCH-005C4-C    Comparación             1 000 vectores EXECUTION_COMPLETED
  R02              exacta/HNSW                            

  BENCH-005C4-C    Comparación             2 500 vectores EXECUTION_COMPLETED
  R03              exacta/HNSW                            

  Primer intento   Ejecución HNSW      No consolidar como REVIEW_REQUIRED
  C4-C             protegida             resultado válido 
  -----------------------------------------------------------------------------

------------------------------------------------------------------------

# 10. BENCH-005B V2 --- Carga transaccional PostgreSQL

## 10.1 Preparación

Se utilizó `pgbench` de PostgreSQL 17.12.

La inicialización generó 100 000 registros de cuentas:

``` text
100000 of 100000 tuples
done in 0.27 s
```

## 10.2 Configuración de carga

  Parámetro                         Valor
  --------------------- -----------------
  Tipo de transacción     TPC-B (sort of)
  Scaling factor                        1
  Query mode                       simple
  Clientes                              1
  Threads                               1
  Duración                   180 segundos
  Reintentos máximos                    1

## 10.3 Resultados

  Métrica                                 Resultado
  ------------------------------------- -----------
  Transacciones procesadas                      942
  Transacciones fallidas                          0
  Transacciones omitidas                          0
  Transacciones por encima de 1000 ms             0
  Latencia media                           2.419 ms
  Desviación estándar                      0.601 ms
  TPS                                      5.233585

## 10.4 Interpretación

La prueba terminó sin transacciones fallidas y con una latencia media
baja para la carga controlada ejecutada.

Sin embargo, se utilizó un único cliente y un único thread. Este
resultado no demuestra capacidad de concurrencia alta ni rendimiento de
producción.

**Estado:** completado.

------------------------------------------------------------------------

# 11. BENCH-005C1 --- JSONB y GIN

## 11.1 Objetivo

Evaluar consultas sobre documentos JSONB y comparar el comportamiento de
una consulta antes y después de incorporar un índice GIN.

## 11.2 Dataset

  Elemento                     Cantidad
  -------------------------- ----------
  Registros totales              10 000
  Registros de alto riesgo        1 000

La prueba evaluó filtros sobre propiedades JSONB, incluyendo una
condición equivalente a:

``` json
{"risk":"high"}
```

## 11.3 Resultados observados

Antes de GIN se observó un recorrido secuencial sobre la tabla:

``` text
Seq Scan on bench_jsonb
Rows Removed by Filter: 9900
Execution Time: 1.513 ms
```

Después de crear el índice GIN, el plan pasó a utilizar un recorrido
basado en bitmap e índice.

En las salidas compartidas se observan ejecuciones posteriores del orden
de décimas de milisegundo o menos, incluyendo una muestra de
aproximadamente 0.077 ms.

## 11.4 Interpretación

-   PostgreSQL puede almacenar y consultar propiedades JSONB.
-   El índice GIN permite acelerar filtros adecuados sobre documentos
    JSONB.
-   El plan de ejecución confirma que el optimizador puede utilizar el
    índice.
-   La ganancia observada depende de la consulta, distribución y tamaño
    del dataset.

No se debe afirmar que cualquier consulta JSONB será más rápida con GIN:
el índice tiene coste de almacenamiento y mantenimiento, y el
optimizador puede elegir otro plan según la selectividad.

**Estado:** completado.

------------------------------------------------------------------------

# 12. BENCH-005C2 V2 --- Entidades y relaciones

## 12.1 Objetivo

Probar una estructura de entidades conectadas mediante relaciones y
recorrer el grafo mediante consultas recursivas.

## 12.2 Dataset

  Elemento       Cantidad
  ------------ ----------
  Entidades        10 000
  Relaciones        9 999

La prueba creó una estructura de relaciones con un índice para facilitar
la búsqueda por entidad de origen.

## 12.3 Recorrido recursivo

Resultado por profundidad:

             Profundidad   Entidades
  ---------------------- -----------
                       0           1
                       1           3
                       2           9
                       3          27
                       4          81
    **Total alcanzable**     **120**

La consulta de recorrido recursivo utilizó un CTE recursivo y un acceso
indexado a las relaciones.

## 12.4 Rendimiento

Se registraron tres ejecuciones del plan con los siguientes tiempos:

  Ejecución     Tiempo de ejecución
  ----------- ---------------------
  1                        0.153 ms
  2                        0.204 ms
  3                        0.184 ms

Otros resultados:

  Operación                     Tiempo registrado
  --------------------------- -------------------
  Crear tabla de entidades              18.536 ms
  Insertar 10 000 entidades             17.305 ms
  Crear tabla de relaciones              4.519 ms
  Insertar 9 999 relaciones            135.337 ms
  Crear índice                           3.650 ms

## 12.5 Almacenamiento

  Elemento         Tamaño
  ------------ ----------
  Entidades        784 kB
  Relaciones     1 024 kB

## 12.6 Interpretación

La prueba demuestra que PostgreSQL puede representar entidades y
relaciones y realizar recorridos recursivos sobre el dataset controlado.

Es una evidencia inicial útil para explorar un modelo de datos de tipo
grafo dentro de Aurevion. No demuestra que PostgreSQL sustituya a
cualquier motor especializado de grafos ni que el comportamiento se
mantenga igual con grafos densos, ciclos complejos o millones de
relaciones.

**Estado:** completado.

------------------------------------------------------------------------

# 13. BENCH-005C3 --- Búsqueda textual bilingüe

## 13.1 Objetivo

Evaluar búsqueda textual en español e inglés con PostgreSQL y un índice
GIN.

## 13.2 Dataset

  Idioma        Documentos
  ----------- ------------
  Español            5 000
  Inglés             5 000
  **Total**     **10 000**

Se verificó la existencia de las configuraciones de texto:

-   `spanish`
-   `english`

## 13.3 Antes del índice GIN

Para la consulta en español se observaron tiempos aproximados de:

-   1.181 ms
-   1.204 ms
-   1.100 ms

Para inglés se registraron muestras aproximadas de:

-   1.064 ms
-   1.261 ms
-   1.134 ms

El plan utilizó `Seq Scan` y descartó 9 950 filas para obtener 50
coincidencias.

## 13.4 Después del índice GIN

El plan cambió a:

-   `Bitmap Index Scan`
-   `Bitmap Heap Scan`

Muestras de ejecución registradas:

  Consulta       Tiempo
  ---------- ----------
  Español      0.134 ms
  Español      0.069 ms
  Español      0.056 ms
  Inglés       0.096 ms
  Inglés       0.044 ms
  Inglés       0.028 ms

Los tiempos corresponden a ejecuciones concretas y pueden variar con
caché, planificación y estado del sistema.

## 13.5 Validación funcional

  Prueba                           Coincidencias
  ------------------------------ ---------------
  Español                                     50
  Inglés                                      50
  Español con variación/plural                50
  Inglés con variación/plural                 50

También se verificó un ranking de relevancia con resultados de ejemplo
en ambos idiomas.

## 13.6 Almacenamiento

  Elemento                      Tamaño
  ------------------------- ----------
  Índice GIN                    672 kB
  Tamaño total registrado     3 032 kB

## 13.7 Interpretación

El benchmark demuestra que PostgreSQL puede ofrecer búsqueda textual
básica en español e inglés, con normalización lingüística y ranking,
usando configuraciones de texto y GIN.

No equivale a un motor de búsqueda empresarial completo. Faltan pruebas
de tolerancia a errores, sinónimos, relevancia avanzada, filtros
combinados, permisos por documento y datasets mucho mayores.

**Estado:** completado.

------------------------------------------------------------------------

# 14. BENCH-005C4-B --- Vectores y búsqueda exacta

## 14.1 Objetivo

Validar almacenamiento vectorial y búsqueda por distancia coseno con
pgvector.

## 14.2 Dataset

  Elemento                            Resultado
  ---------------------------- ----------------
  Vectores                                5 000
  Dimensiones por vector                    128
  Tamaño de vector informado          520 bytes
  Extensión                      pgvector 1.0.0

Se confirmó que los 5 000 vectores tenían 128 dimensiones.

## 14.3 Búsqueda exacta

Se ejecutó una consulta de vecinos más cercanos con distancia coseno y
`LIMIT 10`.

El plan de ejecución utilizó:

-   `Seq Scan`
-   `Sort`
-   `top-N heapsort`

Tiempo de ejecución observado en tres muestras:

  Ejecución       Tiempo
  ----------- ----------
  1             1.478 ms
  2             1.148 ms
  3             1.296 ms

La consulta de ejemplo devolvió el propio vector de referencia con
distancia 0.

## 14.4 Validación de múltiples consultas

Se ejecutaron 100 consultas de validación.

Se observaron 10 resultados por consulta, con distancia mínima 0 y
coincidencia del propio vector en los ejemplos presentados.

## 14.5 Almacenamiento

  Elemento              Tamaño
  -------------- -------------
  Tabla               2 864 kB
  Tamaño total        3 024 kB
  Resultados       8 192 bytes

## 14.6 Recursos

Muestra inicial:

  Recurso                        Valor
  ----------------- ------------------
  CPU                             38 %
  RAM                 17.41 GiB usados
  RAM                          54.82 %
  GPU                              6 %
  VRAM                         11.38 %
  Temperatura GPU              46.1 °C
  Potencia GPU                 28.72 W
  Disco D:                      50.1 %
  Disco C:                     78.78 %

Muestra final:

  Recurso                        Valor
  ----------------- ------------------
  CPU                             38 %
  RAM                 17.41 GiB usados
  RAM                          54.83 %
  GPU                              6 %
  VRAM                         11.38 %
  Temperatura GPU              46.3 °C
  Potencia GPU                 31.45 W

El contenedor terminó con:

``` text
17.91MiB / 768MiB
2.33% RAM
0.05% CPU
Status=exited
ExitCode=0
OOMKilled=false
```

## 14.7 Interpretación

La búsqueda exacta funcionó con 5 000 vectores de 128 dimensiones y
presentó tiempos de ejecución de aproximadamente 1.1 a 1.5 ms en el plan
observado.

Esta prueba no debe confundirse con una comparación de HNSW a 5 000
vectores: el resultado de este benchmark corresponde a búsqueda exacta y
validación funcional.

**Estado:** completado.

------------------------------------------------------------------------

# 15. BENCH-005C4-C --- Comparación exacta frente a HNSW

## 15.1 Objetivo

Comparar búsqueda vectorial exacta con búsqueda aproximada mediante
HNSW, midiendo:

-   Latencia media.
-   Latencia mínima y máxima.
-   Percentil 95.
-   Recall@10.
-   Tamaño del índice.
-   Tiempo de creación del índice.
-   Plan natural del optimizador.
-   Plan forzado para confirmar el uso de HNSW.

La prueba utilizó vectores de 128 dimensiones y consultas de vecinos más
cercanos con distancia coseno.

## 15.2 Parámetros comunes

Los scripts utilizaron, entre otros, los siguientes parámetros de
sesión:

``` sql
SET statement_timeout = '60s';
SET work_mem = '4MB';
SET maintenance_work_mem = '32MB';
SET max_parallel_workers_per_gather = 0;
SET max_parallel_maintenance_workers = 0;
SET jit = off;
```

Configuración de índice:

``` sql
CREATE INDEX ...
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

En la consulta se utilizó:

``` sql
SET hnsw.ef_search = 40;
```

El benchmark comparó los resultados HNSW contra una búsqueda exacta
utilizada como referencia.

------------------------------------------------------------------------

## 15.3 R01 --- 500 vectores

Dataset:

  Elemento                Valor
  --------------------- -------
  Vectores                  500
  Dimensiones               128
  Consultas                  20
  Vecinos solicitados        10

Resultados:

  Métrica                     Exacta       HNSW
  ----------------------- ---------- ----------
  Consultas completadas           20         20
  Latencia media            0.222 ms   0.279 ms
  Latencia mínima           0.127 ms   0.183 ms
  Latencia máxima           0.474 ms   0.443 ms
  P95                       0.317 ms   0.386 ms

Recall@10:

  Métrica                  Resultado
  ---------------------- -----------
  Recall medio                 100 %
  Recall mínimo                100 %
  Consultas comparadas            20

Índice:

  Métrica                    Resultado
  ------------------------ -----------
  Construcción HNSW          75.331 ms
  Tamaño del índice             416 kB
  Tamaño total informado        768 kB

Observación importante: el plan natural eligió recorrido secuencial para
el dataset pequeño. El plan forzado confirmó que HNSW estaba disponible,
pero en esta escala no ofreció una ventaja de latencia frente a la
búsqueda exacta.

**Estado:** `EXECUTION_COMPLETED`.

------------------------------------------------------------------------

## 15.4 R02 --- 1 000 vectores

Dataset:

  Elemento              Valor
  ------------------- -------
  Vectores              1 000
  Dimensiones             128
  Consultas               200
  Consultas exactas       200
  Consultas HNSW          200

Resultados:

  Métrica                     Exacta       HNSW
  ----------------------- ---------- ----------
  Consultas completadas          200        200
  Latencia media            0.296 ms   0.332 ms
  Latencia mínima           0.193 ms   0.232 ms
  Latencia máxima           0.772 ms   0.742 ms
  P95                       0.490 ms   0.510 ms

Recall@10:

  Métrica                  Resultado
  ---------------------- -----------
  Recall medio               97.75 %
  Recall mínimo                 80 %
  Consultas comparadas           200

Índice:

  Métrica                     Resultado
  ------------------------ ------------
  Construcción HNSW          202.319 ms
  Tamaño del índice              816 kB
  Tamaño total informado       1 464 kB

Observación: el plan natural continuó eligiendo búsqueda secuencial para
la consulta puntual. El plan forzado confirmó HNSW, pero la latencia de
la muestra forzada fue superior a la búsqueda exacta.

**Estado:** `EXECUTION_COMPLETED`.

------------------------------------------------------------------------

## 15.5 R03 --- 2 500 vectores

Dataset:

  Elemento              Valor
  ------------------- -------
  Vectores              2 500
  Dimensiones             128
  Consultas               200
  Consultas exactas       200
  Consultas HNSW          200

Resultados:

  Métrica                     Exacta       HNSW
  ----------------------- ---------- ----------
  Consultas completadas          200        200
  Latencia media            0.553 ms   0.431 ms
  Latencia mínima           0.396 ms   0.329 ms
  Latencia máxima           0.937 ms   0.868 ms
  P95                       0.806 ms   0.616 ms

Recall@10:

  Métrica                  Resultado
  ---------------------- -----------
  Recall medio               89.30 %
  Recall mínimo                 60 %
  Consultas comparadas           200

Índice:

  Métrica                     Resultado
  ------------------------ ------------
  Construcción HNSW          687.252 ms
  Tamaño del índice            2 040 kB
  Tamaño total informado       3 576 kB

Observación: el plan natural seleccionó HNSW en esta escala. La latencia
media de HNSW fue menor que la exacta, pero el recall descendió respecto
de R01 y R02.

**Estado:** `EXECUTION_COMPLETED`.

------------------------------------------------------------------------

## 15.6 Comparación consolidada HNSW

  ----------------------------------------------------------------------------
     Dataset     Exacta HNSW media Exacta P95   HNSW P95     Recall     Recall
                  media                                       medio     mínimo
  ---------- ---------- ---------- ---------- ---------- ---------- ----------
         500   0.222 ms   0.279 ms   0.317 ms   0.386 ms      100 %      100 %

       1 000   0.296 ms   0.332 ms   0.490 ms   0.510 ms    97.75 %       80 %

       2 500   0.553 ms   0.431 ms   0.806 ms   0.616 ms    89.30 %       60 %
  ----------------------------------------------------------------------------

## 15.7 Interpretación técnica

Los resultados iniciales muestran:

1.  Para 500 y 1 000 vectores, la búsqueda exacta fue competitiva y más
    rápida en las muestras medidas.
2.  Para 2 500 vectores, HNSW presentó menor latencia media y P95.
3.  El recall disminuyó al aumentar el dataset en esta configuración
    concreta.
4.  La elección del plan por PostgreSQL cambia según el tamaño y los
    costes estimados.
5.  Forzar el índice sirve para diagnosticar su funcionamiento, pero no
    representa necesariamente el plan que conviene utilizar en
    producción.

No se debe seleccionar HNSW únicamente por tener una latencia media
inferior. El recall mínimo del 60 % en R03 necesita investigación si
Aurevion requiere recuperación de información precisa.

Antes de aprobar parámetros de producción se debe definir un objetivo
funcional de recall, por ejemplo un mínimo aceptable para el caso de uso
real. Ese umbral todavía no está formalmente aprobado.

------------------------------------------------------------------------

# 16. Primer intento C4-C interrumpido

Se registró un intento de ejecución HNSW con el resultado:

``` text
=== AUREVION BENCH-005C4-C HNSW ===
STATUS: REVIEW_REQUIRED
Umbral preventivo alcanzado.
Status=exited
ExitCode=0
OOMKilled=false
```

Interpretación:

-   El benchmark se detuvo por la protección preventiva del script.
-   No hay evidencia de que Docker matara el contenedor por falta de
    memoria.
-   `OOMKilled=false`.
-   El proceso terminó de manera controlada según la salida disponible.
-   El resultado no debe mezclarse con los resultados R01, R02 o R03.

No se debe atribuir el motivo exacto a CPU, RAM, GPU o temperatura sin
recuperar el registro de muestras que provocó el umbral.

Posteriormente se ejecutaron R01, R02 y R03, que sí finalizaron con los
marcadores de cierre esperados.

------------------------------------------------------------------------

# 17. Recursos del sistema durante los benchmarks

## 17.1 BENCH-005C4-C-R01: CSV de recursos

Archivo registrado:

``` text
BENCH-005C4-C-R01-20261221-053741-resources.csv
```

Muestras: 4.

  Métrica                        Promedio     Mínimo     Máximo
  ---------------------------- ---------- ---------- ----------
  CPU del equipo                  43.75 %       32 %       54 %
  RAM del equipo                  49.73 %    49.39 %    49.98 %
  GPU                                11 %       10 %       12 %
  VRAM                            10.98 %    10.97 %       11 %
  Temperatura GPU                46.11 °C   45.96 °C   46.50 °C
  Potencia GPU                    34.12 W    31.51 W       39 W
  CPU del contenedor / cuota       3.42 %     0.04 %    13.48 %
  RAM del contenedor               2.27 %     2.01 %     3.04 %
  Uso de D:                       50.35 %    50.35 %    50.35 %

Una muestra durante carga llegó a:

``` text
CPU: 54%
RAM: 49.59%
GPU: 10%
PG CPU quota: 13.48%
PG RAM: 23.35MiB / 768MiB
```

La CPU del contenedor y la cuota deben interpretarse según la fórmula
del script. No son el porcentaje global de CPU de Windows.

------------------------------------------------------------------------

# 18. Línea base de CPU, RAM y GPU

## 18.1 Muestreo de 15 lecturas

Se ejecutó una medición de CPU durante 15 muestras, separadas por 2
segundos.

Valores observados:

``` text
46, 38, 35, 30, 35,
30, 38, 43, 40, 27,
37, 32, 33, 27, 32
```

Resumen:

  Métrica               Resultado
  ------------------- -----------
  CPU promedio            34.87 %
  CPU máximo                 46 %
  CPU mínimo                 27 %
  Muestras \>= 70 %             0
  Muestras \>= 75 %             0

En otra medición:

  Recurso              Resultado
  ----------------- ------------
  CPU                       40 %
  RAM                    51.09 %
  GPU                        5 %
  VRAM usada           1 413 MiB
  VRAM total          12 227 MiB
  Temperatura GPU       46.67 °C
  Potencia GPU           28.70 W

## 18.2 Segunda línea base

Otra ejecución de 15 muestras registró:

  Métrica             Resultado
  ----------------- -----------
  CPU promedio          31.60 %
  CPU máximo               41 %
  CPU mínimo               21 %
  RAM                   48.42 %
  GPU                       6 %
  VRAM usada          1 238 MiB
  Temperatura GPU      45.79 °C
  Potencia GPU          29.74 W

Las dos líneas base corresponden a momentos distintos y no deben
promediarse como si fueran una sola sesión.

------------------------------------------------------------------------

# 19. Auditoría de procesos de Windows

Se realizaron dos mediciones de procesos durante ventanas de
aproximadamente 10 segundos.

Los valores de CPU representan el consumo estimado en esa ventana. Los
valores de RAM corresponden al working set agregado por nombre de
proceso.

## 19.1 Primera muestra: principales procesos por CPU

  Proceso                       Instancias   CPU %    RAM MiB
  --------------------------- ------------ ------- ----------
  webwallpaper64                        12    6.32   1 013.14
  chrome                                17    2.23   1 929.98
  Discord                                6    1.50   1 165.47
  hxn-srv-audio-engine                   1    1.48     110.86
  Spotify                                7    0.80   1 097.94
  RuntimeBroker                          6    0.61     184.03
  SearchHost                             1    0.60     165.27
  StartMenuExperienceHost                1    0.47     194.48
  msedgewebview2                         6    0.42     425.75
  WindowsTerminal                        1    0.32     102.36
  hxn-srv-communication-hub              1    0.22      15.10
  steamwebhelper                         7    0.14   1 037.84
  explorer                               1    0.14     353.53
  wallpaper32                            1    0.13      43.69
  NGENUITY                               1    0.06     217.66

## 19.2 Primera muestra: principales procesos por RAM

  Proceso                 Instancias    RAM MiB
  --------------------- ------------ ----------
  chrome                          17   1 929.98
  Discord                          6   1 165.47
  Spotify                          7   1 097.94
  steamwebhelper                   7   1 037.84
  webwallpaper64                  12   1 013.14
  NVIDIA Overlay                   5     590.80
  msedgewebview2                   6     425.75
  nvcontainer                      3     360.02
  explorer                         1     353.53
  AcPowerNotification              1     268.32
  TextInputHost                    1     250.13
  asus_framework                   7     227.86
  NGENUITY                         1     217.66

## 19.3 Segunda muestra: principales procesos por CPU

  Proceso                       CPU %    RAM MiB
  --------------------------- ------- ----------
  webwallpaper64                 3.66   1 012.26
  hxn-srv-audio-engine           1.52     111.25
  Discord                        0.72   1 141.77
  Spotify                        0.64   1 099.39
  audiodg                        0.42      39.94
  chrome                         0.35   1 926.28
  hxn-srv-communication-hub      0.20      15.08
  WindowsTerminal                0.09     102.84
  GPU Tweak III                  0.07      18.77
  com.docker.backend             0.07     232.15
  NGENUITY                       0.05     219.43
  nvcontainer                    0.05     361.21
  steamwebhelper                 0.04   1 669.64

## 19.4 Segunda muestra: principales procesos por RAM

  Proceso                 Instancias    RAM MiB
  --------------------- ------------ ----------
  chrome                          16   1 926.28
  steamwebhelper                   9   1 669.64
  Discord                          6   1 141.77
  Spotify                          7   1 099.39
  webwallpaper64                  12   1 012.26
  NVIDIA Overlay                   5     582.80
  msedgewebview2                   6     410.15
  nvcontainer                      3     361.21
  explorer                         1     355.07
  Docker Desktop                   3     287.73
  AcPowerNotification              1     268.91
  TextInputHost                    1     250.09
  asus_framework                   7     238.34
  com.docker.backend               2     232.15
  NGENUITY                         1     219.43

## 19.5 Interpretación

Los principales consumidores de memoria observados fueron Chrome, Steam
WebHelper, Discord, Spotify y el sistema de fondos animados.

El proceso `webwallpaper64` también destacó en CPU en las dos muestras.

Esto no significa que deban cerrarse o desinstalarse automáticamente. La
auditoría sirve para identificar posibles fuentes de carga durante
benchmarks futuros.

Una prueba comparativa podría realizarse en dos condiciones:

-   Equipo en uso habitual.
-   Equipo en estado controlado, con aplicaciones no esenciales cerradas
    manualmente por el usuario.

No se deben desactivar servicios del sistema ni aplicaciones de
seguridad para mejorar artificialmente los resultados.

------------------------------------------------------------------------

# 20. Incidencias y correcciones registradas

## 20.1 Docker Desktop no disponible

Se observó el error:

``` text
open //./pipe/dockerDesktopLinuxEngine:
The system cannot find the file specified.
```

La causa inmediata era que Docker Desktop no estaba disponible o no
había terminado de iniciar.

Se utilizó una espera controlada para verificar `docker info` y abrir
Docker Desktop cuando era necesario.

Posteriormente se obtuvo:

``` text
DOCKER OPERATIVO
CPUs=2
RAM_bytes=4108050432
```

**Conclusión:** antes de ejecutar benchmarks Docker, validar el motor y
no asumir que el proceso de escritorio está listo.

## 20.2 Error de sintaxis SQL en la primera validación

Una consulta ejecutada mediante `sh -c` produjo:

``` text
ERROR: syntax error at end of input
LINE 1: SHOW
```

La causa fue la forma en que se combinaron las comillas y el comando
SQL.

Se corrigió utilizando un bloque SQL enviado directamente a `psql` por
entrada estándar, con `ON_ERROR_STOP=1`.

La validación posterior devolvió correctamente:

-   Versión PostgreSQL.
-   Base de datos y usuario.
-   Extensión vector.
-   Disponibilidad HNSW e IVFFlat.
-   Parámetros de configuración.

## 20.3 Contenedor detenido

Se observaron estados como:

``` text
Status=exited
ExitCode=0
OOMKilled=false
```

Esto no constituye un fallo por sí mismo. Los scripts detenían el
contenedor al terminar.

La validación debe distinguir entre:

-   Contenedor detenido de forma esperada.
-   Contenedor que falla al arrancar.
-   Contenedor terminado por error.
-   Contenedor detenido por OOM.

## 20.4 Error de PowerShell con `else`

Después de completar R03 se ejecutó `else` como una instrucción separada
y PowerShell respondió que no reconocía el término.

El benchmark R03 ya había finalizado y reportado:

``` text
STATUS: EXECUTION_COMPLETED
```

El error posterior correspondió a la estructura del comando interactivo
y no invalidó los resultados que ya habían sido registrados.

## 20.5 Archivo incompleto de BENCH-005C2

Se generó un archivo con:

``` text
STATUS: REVIEW_REQUIRED
Docker Desktop no esta disponible.
```

Ese archivo no contenía resultados de benchmark válidos.

Posteriormente se ejecutó BENCH-005C2 V2 con Docker operativo y se
obtuvo el estado `COMPLETED`.

El archivo fallido debe conservarse como registro de incidencia, pero no
utilizarse como evidencia de rendimiento.

------------------------------------------------------------------------

# 21. Criterios de protección para los siguientes benchmarks

Mantener la metodología utilizada en las pruebas más recientes:

## 21.1 Preflight

Antes de ejecutar:

-   Verificar Docker Desktop.
-   Verificar que no existan contenedores ajenos activos.
-   Verificar el contenedor objetivo.
-   Verificar los límites de CPU y memoria.
-   Verificar `pg_isready`.
-   Verificar GPU con `nvidia-smi`.
-   Verificar espacio libre en D:.
-   Registrar una línea base.

## 21.2 Durante la ejecución

-   Tomar muestras periódicas de CPU, RAM, GPU, VRAM, temperatura,
    potencia y consumo del contenedor.
-   Registrar resultados en CSV.
-   Mantener un límite de duración.
-   No permitir que la carga crezca indefinidamente.
-   Intervenir al alcanzar los umbrales acordados.
-   Registrar las muestras que causen una interrupción.

## 21.3 Cierre

-   Verificar que exista el marcador final del SQL.
-   Verificar el estado del proceso de ejecución.
-   Detener el contenedor de pruebas.
-   Verificar `ExitCode`.
-   Verificar `OOMKilled`.
-   Escribir el estado final en el informe.
-   Conservar los archivos TXT, CSV y SQL.

## 21.4 Estados normalizados

  Estado                  Significado
  ----------------------- ------------------------------------------------
  `COMPLETED`             Prueba completada
  `EXECUTION_COMPLETED`   Ejecución SQL y validaciones finalizadas
  `REVIEW_REQUIRED`       Interrupción o condición que requiere revisión
  `INCOMPLETE`            No se completó el benchmark
  `FAILED`                Error confirmado en una etapa necesaria

No convertir automáticamente `REVIEW_REQUIRED` en `COMPLETED` aunque el
contenedor haya terminado con código 0.

------------------------------------------------------------------------

# 22. Evaluación técnica preliminar

Esta sección resume lo que permiten concluir las pruebas, sin convertir
los resultados de laboratorio en decisiones definitivas de arquitectura.

## 22.1 PostgreSQL

La base de datos mostró capacidad para:

-   Consultar documentos JSONB.
-   Indexar propiedades con GIN.
-   Representar entidades y relaciones.
-   Ejecutar recorridos recursivos.
-   Realizar búsqueda textual en español e inglés.
-   Almacenar vectores y consultar distancias.

Por ello, PostgreSQL merece continuar como candidato central para la
persistencia relacional y algunas capacidades de búsqueda.

## 22.2 pgvector

pgvector mostró funcionamiento correcto en el entorno local y permitió
comparar búsqueda exacta con HNSW.

Los resultados muestran que:

-   La búsqueda exacta puede ser competitiva con datasets pequeños.
-   HNSW puede ofrecer ventaja de latencia cuando aumenta el dataset.
-   La calidad de recuperación debe medirse junto con la latencia.
-   Los parámetros de HNSW requieren ajuste.
-   No hay evidencia suficiente para aprobar todavía un tamaño de
    producción.

## 22.3 Búsqueda textual

La prueba bilingüe mostró mejoras al utilizar GIN y configuraciones de
texto específicas.

Esto justifica continuar evaluando búsqueda textual dentro de PostgreSQL
antes de introducir otro servicio solo para ese propósito.

## 22.4 Modelo de entidades y relaciones

El benchmark de entidades mostró que es posible modelar relaciones y
recorrerlas con SQL recursivo.

Todavía falta comparar:

-   Grafos con ciclos.
-   Relaciones de varios tipos.
-   Consultas de varios saltos.
-   Grafos densos.
-   Millones de relaciones.
-   Consultas con filtros y permisos.
-   Costes de escritura y actualización.

## 22.5 GPU e IA

La GPU se mantuvo con utilización baja durante los benchmarks de base de
datos.

No se ha demostrado todavía:

-   Inferencia local de modelos.
-   Embeddings generados localmente.
-   Uso simultáneo de GPU por varios agentes.
-   Consumo VRAM bajo inferencia.
-   Rendimiento de modelos con contexto largo.
-   Impacto de inferencia concurrente sobre Windows.

La RTX 5070 no debe considerarse validada para una carga concreta de IA
hasta ejecutar pruebas específicas.

------------------------------------------------------------------------

# 23. Pruebas pendientes

La siguiente lista representa el trabajo técnico pendiente que se
desprende de los resultados disponibles.

## 23.1 pgvector y recuperación

-   [ ] Recuperar y analizar el motivo exacto del primer corte
    preventivo.
-   [ ] Repetir una prueba HNSW a 2 500 vectores para comprobar
    reproducibilidad.
-   [ ] Evaluar HNSW con distintos valores de `ef_search`.
-   [ ] Evaluar variaciones controladas de `m` y `ef_construction`.
-   [ ] Comparar HNSW frente a IVFFlat.
-   [ ] Medir recall medio, mínimo y P95 de latencia en cada
    configuración.
-   [ ] Probar 5 000 vectores con HNSW bajo límites controlados.
-   [ ] Escalar progresivamente a 10 000, 25 000 y más vectores solo si
    las métricas lo permiten.
-   [ ] Separar el coste de creación del índice del coste de consulta.
-   [ ] Registrar tamaño del índice y memoria durante construcción y
    consulta.

## 23.2 PostgreSQL y carga

-   [ ] Ejecutar pgbench con más de un cliente y thread.
-   [ ] Comparar carga de lectura frente a escritura.
-   [ ] Evaluar conexiones simultáneas.
-   [ ] Medir latencia P95 y P99.
-   [ ] Probar persistencia y reinicio controlado.
-   [ ] Medir impacto de índices en inserciones y actualizaciones.
-   [ ] Revisar checkpoints, WAL y autovacuum.
-   [ ] Evaluar recuperación después de una terminación no planificada
    en un entorno descartable.

## 23.3 Búsqueda y grafo

-   [ ] Aumentar el dataset de búsqueda textual.
-   [ ] Probar consultas con filtros combinados.
-   [ ] Probar sinónimos y tolerancia a errores.
-   [ ] Evaluar grafos con ciclos y relaciones múltiples.
-   [ ] Medir recorridos de varios saltos.
-   [ ] Probar índices alternativos y cardinalidades.
-   [ ] Definir qué capacidades deben permanecer en PostgreSQL y cuáles
    justificarían un servicio especializado.

## 23.4 IA local

-   [ ] Medir inferencia local con un modelo de prueba.
-   [ ] Medir generación de embeddings.
-   [ ] Registrar VRAM y RAM durante inferencia.
-   [ ] Medir latencia por solicitud.
-   [ ] Probar concurrencia controlada.
-   [ ] Evaluar el impacto de inferencia sobre el uso habitual del
    equipo.
-   [ ] Definir si la GPU local será desarrollo, inferencia auxiliar o
    parte del despliegue híbrido.

## 23.5 Infraestructura

-   [ ] Obtener modelo exacto de CPU.
-   [ ] Registrar modelo de placa base y configuración de memoria.
-   [ ] Obtener temperaturas de CPU bajo carga.
-   [ ] Medir rendimiento de almacenamiento con herramientas
    controladas.
-   [ ] Revisar límites WSL2 y Docker con base en las pruebas reales.
-   [ ] Verificar la restauración del respaldo de Docker en un
    procedimiento seguro.
-   [ ] Consolidar un inventario de imágenes, contenedores y volúmenes
    sin borrar elementos.

------------------------------------------------------------------------

# 24. Criterios para cerrar la fase de benchmarks

No se debe pasar a la arquitectura definitiva únicamente porque las
pruebas básicas funcionaron.

La fase debe cerrarse cuando:

1.  Las pruebas principales tengan resultados reproducibles.
2.  Las pruebas interrumpidas estén explicadas o reemplazadas por una
    ejecución válida.
3.  Existan métricas de recursos bajo carga y en reposo.
4.  Se conozcan los límites reales de Docker y WSL2.
5.  Se haya medido el comportamiento de búsqueda exacta, HNSW e IVFFlat.
6.  Se haya definido el objetivo de calidad de recuperación.
7.  Se haya evaluado el rendimiento con concurrencia.
8.  Se hayan identificado los límites del hardware local.
9.  Se haya documentado el coste de operar los componentes.
10. Los requisitos y requerimientos aprobados se hayan relacionado con
    las capacidades técnicas medidas.

El objetivo no es maximizar el número de tecnologías utilizadas. El
objetivo es elegir la arquitectura mínima que cumpla los requerimientos
con margen de crecimiento.

------------------------------------------------------------------------

# 25. Siguiente fase: estructuración de Aurevion

Una vez cerradas las pruebas, se debe volver a los requisitos y
requerimientos aprobados y estructurar el producto.

La revisión debe seguir este orden:

1.  Consolidar requisitos funcionales.
2.  Consolidar requisitos no funcionales.
3.  Identificar actores, roles y permisos.
4.  Definir dominios funcionales.
5.  Definir entidades principales y relaciones.
6.  Definir flujos de ingestión y transformación de datos.
7.  Definir búsqueda textual y semántica.
8.  Definir capacidades y límites de los agentes de IA.
9.  Definir auditoría, trazabilidad y seguridad.
10. Definir arquitectura lógica.
11. Definir arquitectura física e híbrida.
12. Definir observabilidad y operación.
13. Definir límites de recursos y costes.
14. Revisar decisiones con documentación oficial.
15. Aprobar la arquitectura antes de programar.

## 25.1 Documentación que conviene producir

La documentación debe estar dividida, evitando un único documento
excesivamente grande.

Propuesta de organización:

``` text
AUREVION/
│
├── 00-FOUNDATION/
│   ├── PROJECT-CHARTER.md
│   ├── VISION-AND-SCOPE.md
│   └── DECISION-LOG.md
│
├── 01-REQUIREMENTS/
│   ├── FUNCTIONAL-REQUIREMENTS.md
│   ├── NON-FUNCTIONAL-REQUIREMENTS.md
│   ├── ACTORS-AND-ROLES.md
│   └── REQUIREMENTS-TRACEABILITY.md
│
├── 02-BENCHMARKS/
│   ├── HARDWARE-INVENTORY.md
│   ├── LOCAL-ENVIRONMENT.md
│   ├── POSTGRESQL-RESULTS.md
│   ├── VECTOR-SEARCH-RESULTS.md
│   ├── RESOURCE-ANALYSIS.md
│   └── BENCHMARK-INDEX.md
│
├── 03-ARCHITECTURE/
│   ├── SYSTEM-OVERVIEW.md
│   ├── LOGICAL-ARCHITECTURE.md
│   ├── DEPLOYMENT-ARCHITECTURE.md
│   ├── DATA-ARCHITECTURE.md
│   ├── AI-ARCHITECTURE.md
│   ├── SECURITY-ARCHITECTURE.md
│   └── OBSERVABILITY.md
│
├── 04-DATA/
│   ├── DOMAIN-MODEL.md
│   ├── ENTITY-RELATIONSHIPS.md
│   ├── DATA-LIFECYCLE.md
│   └── SEARCH-STRATEGY.md
│
├── 05-OPERATIONS/
│   ├── RESOURCE-BUDGETS.md
│   ├── BACKUP-AND-RECOVERY.md
│   ├── LOCAL-DEVELOPMENT.md
│   └── HYBRID-DEPLOYMENT.md
│
└── 06-IMPLEMENTATION-PLAN/
    ├── PHASES.md
    ├── MILESTONES.md
    └── ACCEPTANCE-CRITERIA.md
```

Esta es una propuesta de organización documental, no una estructura de
código ya creada ni una arquitectura aprobada.

------------------------------------------------------------------------

# 26. Reglas de continuidad para futuras conversaciones

Toda sesión futura sobre Aurevion debe respetar lo siguiente:

1.  No comenzar a programar sin aprobación explícita de la arquitectura.
2.  No olvidar las decisiones de concepto ya registradas.
3.  No asumir que los benchmarks representan producción.
4.  No modificar límites de Docker sin justificarlo con mediciones.
5.  No superar deliberadamente los umbrales de seguridad.
6.  No borrar contenedores, imágenes o volúmenes históricos sin
    inventario y autorización.
7.  No introducir servicios de pago sin evaluar costes y recibir
    aprobación.
8.  No habilitar conexiones remotas inseguras.
9.  No convertir comandos de terceros en instrucciones ejecutables sin
    revisión.
10. Mantener evidencias de ejecución y estados verificables.
11. Utilizar documentación oficial al evaluar tecnologías.
12. Separar hechos medidos, hipótesis y decisiones pendientes.
13. Mantener la documentación técnica modular y bilingüe cuando
    corresponda.
14. Priorizar estabilidad, seguridad y margen de recursos sobre
    benchmarks artificialmente altos.

------------------------------------------------------------------------

# 27. Inventario de evidencias y archivos identificados

Los siguientes nombres se identificaron en los archivos y salidas
compartidas. Las rutas locales se muestran cuando aparecieron
explícitamente en la conversación.

## 27.1 Benchmarks PostgreSQL y búsqueda

  ---------------------------------------------------------------------------------------
  Archivo                                             Contenido
  --------------------------------------------------- -----------------------------------
  `BENCH-005B-V2-20261219-133007-LOAD.txt`            Salida pgbench de 180 segundos

  `BENCH-005C1-20261220-021800.txt`                   JSONB y GIN

  `BENCH-005C2-V2-20261220-121146.txt`                Entidades y relaciones

  `BENCH-005C3-20261220-121541.txt`                   Búsqueda textual bilingüe

  `BENCH-005C4-B-20261220-161002.txt`                 5 000 vectores y búsqueda exacta

  `BENCH-005C4-C-R01-20261221-053741.txt`             HNSW con 500 vectores

  `BENCH-005C4-C-R01-20261221-053741-resources.csv`   Recursos durante R01

  `BENCH-005C4-C-R01-20261221-053741.sql`             SQL de R01

  `BENCH-005C4-C-R02-20261221-054421.txt`             HNSW con 1 000 vectores

  `BENCH-005C4-C-R02-20261221-054421-resources.csv`   Recursos durante R02

  `BENCH-005C4-C-R02-20261221-054421.sql`             SQL de R02

  `BENCH-005C4-C-R03-20261221-055021.txt`             HNSW con 2 500 vectores

  `BENCH-005C4-C-R03-20261221-055021-resources.csv`   Recursos durante R03

  `BENCH-005C4-C-R03-20261221-055021.sql`             SQL de R03
  ---------------------------------------------------------------------------------------

## 27.2 Incidencias

  -------------------------------------------------------------------------
  Archivo                               Contenido
  ------------------------------------- -----------------------------------
  `BENCH-005C2-20261220-120441.txt`     Preflight fallido por Docker no
                                        disponible

  `BENCH-005C4-C-20261221-052954.txt`   Primer intento HNSW interrumpido
                                        por umbral preventivo
  -------------------------------------------------------------------------

## 27.3 Evidencias de entorno

También se compartieron salidas de PowerShell con:

-   `docker info`
-   `docker ps`
-   `docker ps -a`
-   `docker images`
-   `docker system df`
-   `docker inspect`
-   `nvidia-smi`
-   `Get-Volume`
-   `Get-CimInstance`
-   `Get-Process`
-   `wsl -d Ubuntu -- nproc`
-   `wsl -d Ubuntu -- free -h`
-   `Get-FileHash`

Los archivos originales de benchmark deben conservarse como evidencia
primaria. Este documento resume sus resultados, pero no sustituye los
logs originales ni los CSV.

------------------------------------------------------------------------

# 28. Estado final de continuidad

## Situación actual conocida

-   El entorno local de Docker ha funcionado correctamente en
    ejecuciones posteriores a los primeros fallos de arranque.
-   PostgreSQL 17.12 funciona.
-   pgvector 1.0.0 funciona.
-   HNSW e IVFFlat están disponibles.
-   JSONB, GIN, relaciones recursivas y búsqueda textual bilingüe han
    sido probados.
-   La búsqueda exacta de 5 000 vectores ha sido probada.
-   HNSW se ha comparado con búsqueda exacta en datasets de 500, 1 000 y
    2 500 vectores.
-   La calidad de recuperación HNSW requiere ajuste y nuevas pruebas.
-   El uso de recursos observado se mantuvo por debajo de los umbrales
    de intervención en las muestras completadas que se han podido
    revisar.
-   Existe un primer intento interrumpido por protección preventiva que
    debe conservarse como incidencia.
-   Se ha identificado consumo de RAM relevante de aplicaciones de uso
    habitual.
-   No existe una conexión persistente de este chat con PowerShell.
-   El desarrollo del producto no ha comenzado.

## Próximo objetivo

**Terminar la validación técnica pendiente, consolidar los resultados y
volver a estructurar Aurevion utilizando los requisitos y requerimientos
aprobados.**

La siguiente decisión importante no es qué framework programar. Es
determinar, con evidencia suficiente, qué componentes merecen formar
parte de la arquitectura, cuáles no son necesarios y qué límites de
operación deben respetar.

------------------------------------------------------------------------

**Fin del documento.**

*Documento de continuidad elaborado a partir de la información,
comandos, salidas y archivos compartidos en la conversación. Los
resultados no documentados o no reproducibles se mantienen como
pendientes de validación.*
