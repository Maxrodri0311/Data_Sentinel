# Prompt de Contexto: Estrategias Senior por Fase (Para Investigación en Perplexity)

**Instrucción para el LLM (Perplexity/Claude/ChatGPT):**
Actúa como un **Principal Staff Software Engineer & Data Scientist**. Estoy desarrollando un proyecto de backend empresarial orientado a Finanzas, Seguridad e Inteligencia Artificial llamado "Data Sentinel" para mi portafolio nivel Senior.

Ya analizamos la Fase 4 (Machine Learning) y obtuvimos excelentes resultados (como usar un enfoque híbrido, generar narrativas de riesgo con SHAP y cargar modelos como singleton). Ahora quiero que apliques exactamente ese mismo nivel de profundidad, creatividad y visión empresarial a las **otras fases del proyecto por separado**.

A continuación, te detallo el estado y objetivo de cada fase. Para **CADA UNA DE LAS FASES (1, 2, 3 y 5)**, necesito que me proporciones las **10 mejores estrategias de alto impacto, alternativas tecnológicas, o funcionalidades avanzadas** que eleven esa fase en particular a un nivel de obra maestra técnica (Enterprise-Grade).

---

## 📌 Contexto General y Tecnologías Base
- **Backend:** Python, FastAPI (Asíncrono), Pydantic.
- **Base de Datos:** PostgreSQL, SQLAlchemy, Alembic.
- **Seguridad:** Criptografía Simétrica (AES-256-GCM), Hashing Irreversible (SHA-256).

---

## 🏗️ FASE 1: Infraestructura y DB Versionada (DBA Core)
**Estado Actual:** Despliegue en Docker. Diseño relacional (`vendors`, `invoices`, `transactions`, `audit_logs`). Implementé inmutabilidad estricta: un Trigger PL/pgSQL bloquea cualquier intento de `UPDATE` o `DELETE` en los logs de auditoría, haciéndola una tabla *Append-Only*.
**🎯 Tu Tarea para la Fase 1:** Dame 10 estrategias avanzadas para mejorar la base de datos y la infraestructura. Considera temas como: particionamiento de tablas volumétricas, índices avanzados (B-Tree vs GIN), alta disponibilidad, manejo de migraciones cero-downtime, o estrategias de backup/restore para entornos financieros.

---

## 🔒 FASE 2: GRC e Ingesta Segura (Information Security)
**Estado Actual:** Endpoints asíncronos (`BackgroundTasks` de FastAPI) para recibir payloads sin bloquear el servidor. Módulo criptográfico que aplica Enmascaramiento de PII (emails), Cifrado Reversible (AES-256-GCM para cuentas) y Hashing con Salt Estático (SHA-256 para Tax IDs, permitiendo búsquedas indexadas ofuscadas).
**🎯 Tu Tarea para la Fase 2:** Dame 10 estrategias avanzadas para la seguridad y la ingesta. Considera temas como: rotación de llaves criptográficas (Key Management), Rate Limiting, protección contra payloads maliciosos, validaciones avanzadas de Pydantic, o integración de colas robustas (Redis/Celery) si BackgroundTasks se queda corto.

---

## ⚖️ FASE 3: Integridad de Datos (Finanzas y Criptografía)
**Estado Actual:** Algoritmo de conciliación contable cruzando transacciones contra facturas. Aplica *Tolerancia Porcentual Dinámica* para aceptar pequeñas variaciones (ej. fluctuación de divisas). Implementé un *Ledger Criptográfico (Hash-Chaining)* donde cada log de auditoría firma el registro usando `SHA256(payload_actual + hash_log_anterior)`.
**🎯 Tu Tarea para la Fase 3:** Dame 10 estrategias avanzadas para la integridad financiera. Considera temas como: manejo de concurrencia y bloqueos optimistas/pesimistas en transacciones financieras, árboles de Merkle para verificación de integridad rápida, o manejo avanzado de cross-currency (multi-moneda).

---

## 📊 FASE 5: Reportes y Observabilidad (BI & DevOps)
**Estado Actual:** Endpoint de exportación de reportes Excel (Pandas/Openpyxl) con formato condicional. Observabilidad básica inyectando un `correlation_id` global a través de HTTP Middlewares en FastAPI. Documentación Swagger autogenerada.
**🎯 Tu Tarea para la Fase 5:** Dame 10 estrategias avanzadas para la observabilidad y reportería. Considera temas como: OpenTelemetry, Tracing distribuido, logs estructurados en JSON, exportación asíncrona de reportes pesados, métricas de Prometheus/Grafana, o Health Checks avanzados.
