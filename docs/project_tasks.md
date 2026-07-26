# Project Tasks: Data Sentinel Desarrollo Granular

Este checklist detalla todas las tareas del desarrollo del pipeline de principio a fin, separadas por fases lógicas de ingeniería.

---

## 📌 Fase 1: Infraestructura y DB Versionada (Foco: DBA & DevOps)
- [x] **Tarea 1.1: Configuración de Docker**
  - Crear el archivo `Dockerfile` para la aplicación FastAPI.
  - Crear el archivo `docker-compose.yml` para levantar PostgreSQL y PgAdmin locales.
- [x] **Tarea 1.2: Inicialización del Esquema SQL (DDL)**
  - Crear el script `docker/postgres-init/init.sql` con las tablas maestras (`vendors`, `invoices`, `transactions`, `reconciliation_runs`, `audit_logs`).
  - Cargar los índices de rendimiento y el trigger PL/pgSQL que hace inmutable la tabla `audit_logs`.
- [x] **Tarea 1.3: Configuración de Alembic para Migraciones**
  - Inicializar Alembic en el directorio raíz.
  - Configurar `alembic.ini` y `env.py` para conectarse a la base de datos de Docker usando variables de entorno.
- [x] **Tarea 1.4: Conexión ORM y Modelos**
  - Crear `app/infrastructure/db/database.py` (inicialización de motor SQLAlchemy).
  - Crear `app/infrastructure/db/models.py` mapeando las tablas relacionales.
- [x] **Tarea 1.5: Tests Unitarios de Base de Datos**
  - Crear `tests/test_database.py`.
  - Probar conexiones, restricciones de montos positivos y verificar que el trigger bloquee cualquier sentencia `UPDATE` o `DELETE` en logs de auditoría.

---

## 📌 Fase 2: Ingesta Segura y Masking de PII (Foco: GRC & Seguridad)
- [ ] **Tarea 2.1: Bootstrap de FastAPI**
  - Crear `app/main.py` y configurar CORS, middlewares de errores y el cargador de variables de entorno `.env`.
- [ ] **Tarea 2.2: Endpoint de Carga Asíncrono**
  - Crear `app/api/v1/endpoints/upload.py`.
  - Implementar la recepción de archivos CSV/JSON mediante `UploadFile` y procesar el parseo en segundo plano usando `BackgroundTasks` de FastAPI.
- [ ] **Tarea 2.3: Módulo de Criptografía y Seguridad**
  - Crear `app/infrastructure/security/encryption.py`.
  - Programar helpers para:
    - Enmascaramiento parcial de emails en memoria.
    - Hash irreversible SHA256 con Salt (para Tax IDs/Identificadores).
    - Cifrado y descifrado simétrico AES-256 (para números de cuentas bancarias).
- [ ] **Tarea 2.4: Esquemas de Validación Pydantic**
  - Crear `app/schemas/transaction.py` y `app/schemas/response.py` para asegurar contratos de datos estrictos.
- [ ] **Tarea 2.5: Tests Unitarios de Seguridad**
  - Crear `tests/test_security.py` verificando enmascaramiento, cifrado y hash.

---

## 📌 Fase 3: Algoritmo de Conciliación y Hash-Chaining (Foco: Data Integrity)
- [ ] **Tarea 3.1: Algoritmo de Conciliación Contable**
  - Crear `app/application/use_cases/reconciliation.py`.
  - Diseñar lógica de cruce por montos, tolerancia porcentual dinámica, fechas de corte y monedas.
- [ ] **Tarea 3.2: Registro Ledger Criptográfico (Hash-Chaining)**
  - Crear `app/infrastructure/logging/audit.py`.
  - Programar la función que calcula el hash acumulativo: `SHA256(payload + hash_anterior)` para la tabla `audit_logs` garantizando que no haya huecos ni alteraciones en el historial.
- [ ] **Tarea 3.3: Endpoint de Conciliación**
  - Crear `app/api/v1/endpoints/reconcile.py` y conectar la ejecución de la corrida de reconciliación en la base de datos.
- [ ] **Tarea 3.4: Tests Unitarios de Conciliación**
  - Crear `tests/test_reconciliation.py` para validar cruces perfectos, variaciones toleradas y fallos de coincidencia.

---

## 📌 Fase 4: Microservicio de ML y Explicabilidad (Foco: Data Science)
- [ ] **Tarea 4.1: Script de Entrenamiento de Isolation Forest**
  - Crear `scripts/train_anomaly_model.py`.
  - Generar un dataset sintético realista con transacciones fraudulentas (montos atípicos, horarios sospechosos) y entrenar un modelo Isolation Forest. Guardar el archivo `.pkl`.
- [ ] **Tarea 4.2: Módulo Inferencia de ML**
  - Crear `app/infrastructure/ml/anomaly_detector.py` para cargar el modelo y predecir el score de riesgo en tiempo de ejecución.
- [ ] **Tarea 4.3: Endpoint de Consulta Explicable**
  - Crear `app/api/v1/endpoints/anomalies.py` retornando el listado de anomalías justificando el porqué de la puntuación de riesgo.
- [ ] **Tarea 4.4: Middlewares de Observabilidad**
  - Añadir tracing con `correlation_id` y structured logging JSON para todas las solicitudes.

---

## 📌 Fase 5: Reportes y Documentación de Portafolio (Foco: BI & QA)
- [ ] **Tarea 5.1: Exportador Financiero a Excel**
  - Programar exportador usando `pandas` y `openpyxl` con formato condicional en celdas de discrepancias contables.
- [ ] **Tarea 5.2: Documentación OpenAPI e Hitos**
  - Generar la documentación interactiva Swagger y completar el archivo `docs/architecture.md`.
- [ ] **Tarea 5.3: README y Video Walkthrough**
  - Diseñar el `README.md` final con diagramas Mermaid integrados y enlaces a los videos explicativos en Loom/YouTube.
