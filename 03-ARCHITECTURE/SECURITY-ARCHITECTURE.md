> Estado: APROBADO (v1.0) — Gate 3 superado el 27/12/2026

# AUREVION — Arquitectura de Seguridad (Security Architecture)

**Versión:** 1.0 (Aprobado — Gate 3)  
**Fecha:** 27 de diciembre de 2026  
**Documentos relacionados:** [`ACTORS-AND-ROLES.md`](../01-REQUIREMENTS/ACTORS-AND-ROLES.md) | [`AI-ARCHITECTURE.md`](./AI-ARCHITECTURE.md) | [`LOCAL-ENVIRONMENT.md`](../02-BENCHMARKS/LOCAL-ENVIRONMENT.md)

---

## 1. Modelo de Amenazas (Enfoque STRIDE + OWASP LLM Top 10)

| ID Amenaza | Vector de Ataque | Impacto | Contramedida Arquitectónica |
| :--- | :--- | :--- | :--- |
| **THR-01** | **Exposición accidental de servicios locales a Internet** | Acceso no autorizado al equipo privado del propietario | Bind exclusivo en `127.0.0.1` en local; prohibido exponer puertos de administración o MCP sin TLS + AuthN fuerte (`RNF-010`). |
| **THR-02** | **Escalada de privilegios o fuga lateral en grafos/vectores** | Usuario accede o infiere entidades `restricted` | Doble defensa: filtrado ABAC en capa de aplicación + políticas **Row-Level Security (RLS)** en PostgreSQL (poda por salto en `WITH RECURSIVE`). |
| **THR-03** | **Prompt Injection indirecto en documentos de terceros** | Documento malicioso intenta instruir al agente para exfiltrar o alterar datos | Delimitación estricta de evidencia como dato no confiable, lista blanca de herramientas de solo lectura/borrador y aprobación HITL (`RNF-011`). |
| **THR-04** | **Fuga de credenciales o claves API** | Compromiso de cuentas o cargos no autorizados | Cero secretos en repositorio/imágenes; variables de entorno locales ignoradas por Git o gestor de secretos en híbrido (`RNF-012`). |
| **THR-05** | **Alteración o borrado de evidencia de auditoría** | Encubrimiento de accesos indebidos o acciones de agentes | Esquema `audit` con rol `aurevion_app` restringido únicamente a `INSERT`/`SELECT` (sin `UPDATE`/`DELETE`, `RNF-014`). |
| **THR-06** | **Denegación de servicio local (exhaustión CPU/RAM/Disco)** | Bloqueo del host por consulta recursiva explosiva o carga masiva | Cuotas Docker explícitas, *fan-out cap* en grafos, `statement_timeout`, límite de tamaño de archivos y guarda 70 % / 75 %. |
| **THR-07** | **Envío inadvertido de datos confidenciales/PII a LLMs externos** | Violación de privacidad (`ADR-014`) | Procesamiento local por defecto; enrutador de clasificación bloquea envío de fragmentos confidenciales/PII a APIs externas sin anonimización o aprobación explícita. |

---

## 2. Autenticación y Autorización

- **Autenticación (AuthN):**
  - Entorno local MVP: Autenticación local con contraseñas hasheadas con **Argon2id**, sesiones/tokens JWT de corta duración (`15 min`) con *refresh token* rotatorio seguro (`HttpOnly`, `SameSite=Strict`).
  - Evolución híbrida/empresarial: Soporte estándar **OIDC / OAuth 2.0** (compatible con Keycloak open-source, Google Workspace o Entra ID).
- **Autorización (AuthZ):**
  - Evaluación centralizada de **RBAC + ABAC** en middleware y capa de servicio, reforzada mediante variables de sesión en PostgreSQL (`SET LOCAL app.current_tenant_id`, `app.current_clearance`) para políticas RLS cuando se habilite modo multitenant (`Q-10`).

---

## 3. Protección de Datos en Tránsito, en Reposo y Secretos

- **En tránsito:** En local, tráfico confinado a loopback (`127.0.0.1`) y red interna privada de Docker Compose; en despliegue híbrido/remoto, **TLS 1.3 obligatorio** (proxy inverso tipo Caddy/Nginx/Traefik con certificados automatizados) y TLS en conexiones PostgreSQL (`sslmode=verify-full`).
- **En reposo:** Cifrado a nivel de volumen/disco (BitLocker en Windows local / volúmenes cifrados gestionados en nube híbrida) más verificación de integridad `SHA-256` en respaldos.
- **Secretos:** Plantilla `.env.example` sin valores reales; archivo `.env` local excluido del control de versiones; rotación periódica de claves API y contraseñas de base de datos.

---

## 4. Higiene Operativa y Auditoría Inmutable

- **Sin ejecución automática desde texto externo:** Se mantiene la regla de la Sección 8.2 del documento maestro: ninguna salida de terminal, documento ingerido o respuesta de agente se convierte automáticamente en comando ejecutable del sistema operativo.
- **Auditoría completa:** Toda llamada autenticada a recursos sensibles, cambio de ontología, exportación de caso o paso de agente queda registrada en `audit.audit_events` con marca temporal UTC, actor, recurso, decisión y hash de contexto.
