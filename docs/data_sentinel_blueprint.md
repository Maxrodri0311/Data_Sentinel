# Data Sentinel: Enterprise Data Quality, Security, and Integrity Pipeline
**Blueprint de Arquitectura de Nivel Producción para Portafolio**

Este documento detalla el plano de construcción técnico de **Data Sentinel**, un pipeline unificado diseñado para servir como el pilar principal de tu portafolio técnico. Combina los requerimientos de ciberseguridad, administración de bases de datos, lógica de reconciliación financiera y análisis predictivo en un único repositorio limpio y profesional.

---

## 1. Mapeo de Valor Estratégico para los Roles Objetivo

Este proyecto está diseñado para que, al ver el repositorio, los reclutadores de los 6 roles objetivo encuentren evidencia irrefutable de tus habilidades:

| Área Técnica | Rol Objetivo | Evidencia en el Repositorio |
| :--- | :--- | :--- |
| **Bases de Datos (DBA)** | Junior Database Administrator | Tablas maestras/detalle normalizadas, restricciones `CHECK`, índices optimizados y un trigger PL/pgSQL que hace inmutable la tabla de auditoría. |
| **Ciberseguridad y GRC** | Associate Business Analyst (GRC) | Enmascaramiento criptográfico de información sensible (PII), logs de auditoría estrictamente inmutables (NIST SP 800-53) y trazabilidad por `correlation_id`. |
| **Ingeniería de Datos** | Graduate Data Scientist / Data Engineer | Arquitectura modular de software (Clean Architecture), pipelines ETL con validación robusta y control de versiones de la base de datos con Alembic. |
| **Analítica Financiera** | Financial Data Analyst / FP&A Specialist | Algoritmo lógico de conciliación (reconcile transactions vs invoices), cálculo de discrepancias, detección de variaciones y exportador a Excel. |
| **Logística y Negocios** | Supply Chain Analyst Intern | Capacidad de procesar y validar grandes lotes de datos comerciales (invoices, transacciones) y modelar flujos estructurados de tickets de error en Jira/Zoho. |

---

## 2. Estructura de Directorios del Repositorio (Clean Architecture)

Esta estructura modular separa el dominio de negocio de los detalles de infraestructura (PostgreSQL, APIs, ML):

```text
data-sentinel/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Punto de entrada de FastAPI y carga de rutas
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py        # Centralizador de endpoints
│   │       └── endpoints/
│   │           ├── upload.py    # Procesamiento de archivos (CSV/JSON)
│   │           ├── reconcile.py # Lógica de conciliación
│   │           └── anomalies.py # Filtros y reportes de alertas de ML
│   ├── application/
│   │   ├── __init__.py
│   │   └── use_cases/
│   │       ├── data_validation.py  # Lógica de validación (Great Expectations/Pandas)
│   │       └── reconciliation.py   # Algoritmo de cruce y variaciones
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities.py          # Modelos de dominio puros
│   │   └── exceptions.py        # Excepciones personalizadas del sistema
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── db/
│   │       ├── database.py      # Configuración de SQLAlchemy y sesiones
│   │       └── models.py        # Modelos ORM correspondientes al DDL SQL
│   │   ├── ml/
│   │       ├── anomaly_detector.py # Inferencia con modelo Scikit-Learn
│   │       └── model_assets/    # Archivos binarios del modelo (joblib/pkl)
│   │   ├── security/
│   │       └── encryption.py    # Lógica de hash (SHA256) y enmascaramiento de PII
│   │   └── logging/
│   │       └── audit.py         # Logger de auditoría inmutable
│   └── schemas/
│       ├── __init__.py
│       ├── transaction.py       # Validaciones Pydantic de entrada
│       └── response.py          # Formatos Pydantic de salida de la API
├── alembic/                     # Migraciones versionadas
├── tests/
│   ├── __init__.py
│   ├── test_validation.py       # Pruebas unitarias de calidad de datos
│   └── test_reconciliation.py   # Pruebas unitarias de lógica financiera
├── docker/
│   └── postgres-init/           # Scripts de inicialización de BD
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 3. Esquema Operativo de PostgreSQL (DDL Completo)

Ejecuta este script en PostgreSQL para inicializar la base de datos de **Data Sentinel**. Incluye restricciones de integridad y la inmutabilidad de logs de auditoría:

```sql
-- Habilitar extensión criptográfica para enmascaramientos y hashes
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. TABLA MAESTRA: PROVEEDORES (VENDORS)
CREATE TABLE vendors (
    vendor_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_name VARCHAR(255) NOT NULL,
    tax_identifier_hash VARCHAR(64) NOT NULL UNIQUE, -- Identificador fiscal enmascarado (SHA256)
    contact_email_masked VARCHAR(255) NOT NULL,       -- Email enmascarado (ej. m***@domain.com)
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_vendor_status CHECK (status IN ('ACTIVE', 'SUSPENDED', 'INACTIVE'))
);

-- 2. TABLA DETALLE: FACTURAS DE PROVEEDORES (INVOICES)
CREATE TABLE invoices (
    invoice_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_id UUID NOT NULL REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
    invoice_number VARCHAR(100) NOT NULL,
    amount NUMERIC(15, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    invoice_date DATE NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'UNPAID',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_invoice_amount CHECK (amount > 0),
    CONSTRAINT chk_invoice_dates CHECK (due_date >= invoice_date),
    CONSTRAINT chk_invoice_status CHECK (status IN ('UNPAID', 'PARTIALLY_PAID', 'PAID', 'VOID'))
);

-- 3. TABLA OPERATIVA: TRANSACCIONES BANCARIAS/PAGOS (TRANSACTIONS)
CREATE TABLE transactions (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_id UUID NOT NULL REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
    reference_number VARCHAR(100) NOT NULL UNIQUE,
    amount NUMERIC(15, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    transaction_date TIMESTAMP WITH TIME ZONE NOT NULL,
    risk_score NUMERIC(5, 2) DEFAULT 0.00,        -- Calculado por el servicio de ML
    anomaly_status VARCHAR(50) NOT NULL DEFAULT 'NORMAL',
    correlation_id UUID NOT NULL,                  -- Para trazar todo el lote de carga
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_transaction_amount CHECK (amount > 0),
    CONSTRAINT chk_transaction_risk CHECK (risk_score >= 0.00 AND risk_score <= 100.00),
    CONSTRAINT chk_transaction_anomaly CHECK (anomaly_status IN ('NORMAL', 'SUSPICIOUS', 'CONFIRMED_FRAUD'))
);

-- 4. TABLA DE CONCILIACIÓN: HISTORIAL DE EJECUCIONES (RECONCILIATION_RUNS)
CREATE TABLE reconciliation_runs (
    run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    total_records_processed INT NOT NULL DEFAULT 0,
    matched_records INT NOT NULL DEFAULT 0,
    unmatched_records INT NOT NULL DEFAULT 0,
    total_variance NUMERIC(15, 2) NOT NULL DEFAULT 0.00, -- Suma de discrepancias encontradas
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING',
    CONSTRAINT chk_run_status CHECK (status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED'))
);

-- 5. TABLA DE CONTROL GRC: LOGS DE AUDITORÍA INMUTABLES (AUDIT_LOGS)
CREATE TABLE audit_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type VARCHAR(100) NOT NULL,
    actor VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    entity_type VARCHAR(100) NOT NULL,            -- e.g., 'TRANSACTION', 'INVOICE'
    entity_id UUID NOT NULL,
    payload_hash VARCHAR(64) NOT NULL,             -- Hash de verificación de integridad del payload
    details JSONB,                                 -- Información adicional del evento
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ========================================================================
-- CREACIÓN DE ÍNDICES OPTIMIZADOS (Recomendación Senior DBA)
-- ========================================================================
CREATE INDEX idx_invoices_vendor_date ON invoices(vendor_id, invoice_date);
CREATE INDEX idx_transactions_vendor_risk ON transactions(vendor_id, risk_score);
CREATE INDEX idx_transactions_correlation ON transactions(correlation_id);
CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_created_at ON audit_logs(created_at);

-- ========================================================================
-- IMPLEMENTACIÓN DEL MODO APPEND-ONLY EN AUDIT_LOGS (Trigger GRC e Inmutabilidad)
-- ========================================================================
CREATE OR REPLACE FUNCTION prevent_audit_update_delete()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Audit logs are immutable. Updates and deletions are strictly prohibited.';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_prevent_audit_change
BEFORE UPDATE OR DELETE ON audit_logs
FOR EACH ROW EXECUTE FUNCTION prevent_audit_update_delete();
```

---

## 4. Diseño del API y Flujos de Endpoints

### Endpoint 1: Ingesta de Lotes
* **Ruta**: `POST /api/v1/upload`
* **Descripción**: Recibe archivos con transacciones crudas de proveedores, genera un `correlation_id` único, procesa la limpieza del PII enmascarándolo en memoria y guarda los registros pendientes de validación.
* **Payload (Multipart Form-Data)**:
  * `file`: Archivo CSV o JSON.
* **Respuesta (JSON)**:
  ```json
  {
    "batch_id": "4a5c9f52-5a21-4f11-9a2c-9a4f4e1f547c",
    "filename": "vendor_transactions_july.csv",
    "records_detected": 150,
    "pii_fields_masked": ["email", "tax_id"],
    "correlation_id": "9f11f4d9-ef2b-4029-9ba7-d7d8e8b2b938",
    "status": "QUEUED"
  }
  ```

### Endpoint 2: Reconciliación Financiera
* **Ruta**: `POST /api/v1/reconcile`
* **Descripción**: Compara transacciones de pago con facturas correspondientes. Detecta discrepancias de montos (variaciones) o retrasos de fechas. Genera un reporte de auditoría.
* **Payload (JSON)**:
  ```json
  {
    "run_id": "8a4b2c1d-11ef-22ef-33ef-44ef55ef66ef",
    "reconciliation_criteria": "EXACT_AMOUNT_AND_VENDOR",
    "tolerance_percent": 1.00
  }
  ```
* **Respuesta (JSON)**:
  ```json
  {
    "run_id": "8a4b2c1d-11ef-22ef-33ef-44ef55ef66ef",
    "status": "COMPLETED",
    "total_processed": 150,
    "exact_matches": 132,
    "unmatched_discrepancies": 18,
    "total_variance_usd": 4250.50,
    "audit_log_registered": "f2a1b9c3-4d5e-6f7a-8b9c-0d1e2f3a4b5c"
  }
  ```

### Endpoint 3: Consulta de Anomalías (Data Science)
* **Ruta**: `GET /api/v1/anomalies`
* **Descripción**: Retorna los registros evaluados con un `risk_score` superior al umbral configurado por el modelo de ML (ej. > 70.00).
* **Parámetros Query**:
  * `min_score`: float (default `70.00`).
  * `status`: string (default `SUSPICIOUS`).
* **Respuesta (JSON)**:
  ```json
  {
    "timestamp": "2026-07-06T18:40:00Z",
    "anomalies_detected": 2,
    "records": [
      {
        "transaction_id": "c7a8b9d0-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
        "vendor_name": "Aero Cargo Services Inc.",
        "amount": 250000.00,
        "risk_score": 89.50,
        "features_triggered": ["unusual_volume_spike", "out_of_hours_execution"],
        "anomaly_status": "SUSPICIOUS"
      }
    ]
  }
  ```

---

## 5. Hoja de Ruta de Implementación (GitHub Milestones)

* **Fase 1: Inicialización & Estructura DBA**: Crear la estructura de directorios, el docker-compose de PostgreSQL y ejecutar el script DDL básico. Configurar SQLAlchemy.
* **Fase 2: Pipeline de Ingesta & Seguridad**: Desarrollar la API de FastAPI con endpoints `/upload`. Escribir el módulo de seguridad (`encryption.py`) para hash de identificadores y enmascaramiento de PII.
* **Fase 3: Algoritmo de Conciliación & Logs**: Escribir la lógica en `reconciliation.py`. Crear los tests unitarios con `pytest` para verificar que la tolerancia matemática y las variaciones se calculen correctamente. Habilitar los logs append-only.
* **Fase 4: Servicio de ML & Dashboard**: Integrar un clasificador básico de Scikit-Learn en FastAPI para inferencia de anomalías. Generar reportes finales exportables a Excel con `pandas` y documentar el repositorio con el `README.md`.

---

## 6. Prompt Maestro de Generación (Copiar y Usar con Antigravity)

Cuando estés listo para escribir el código del proyecto, usa este prompt maestro para que te guíe en la creación de cada archivo de forma limpia y consistente:

```markdown
Hola. Vamos a construir el proyecto "Data Sentinel: An Enterprise Data Quality & Security Pipeline" desde cero en nuestro workspace.
Sigue estrictamente la arquitectura modular (app/api, app/application, app/domain, app/infrastructure, app/schemas).

Quiero que crees y configures el primer módulo básico. Por favor, genera los siguientes archivos asegurando código limpio y sin banners artificiales:
1. Dockerfile y docker-compose.yml para levantar PostgreSQL y la aplicación FastAPI.
2. app/infrastructure/db/database.py configurando SQLAlchemy con variables de entorno.
3. app/infrastructure/db/models.py que implemente los modelos ORM mapeados exactamente al script SQL DDL de la base de datos (vendors, invoices, transactions, reconciliation_runs, audit_logs).

Escribe el código completo de cada archivo respetando las buenas prácticas de Python y base de datos (relaciones, tipos de datos correctos e integridad referencial).
```
