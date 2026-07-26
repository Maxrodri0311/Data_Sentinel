# Data Sentinel: Enterprise Data Quality & Security Pipeline
**Especificación Técnica de Arquitectura (Nivel Senior)**

Este documento define la arquitectura, el diseño de la base de datos y la estrategia de seguridad de **Data Sentinel**, un pipeline de producción diseñado para la ingesta, validación, conciliación y auditoría de transacciones financieras de proveedores.

---

## 1. Tres Pilares Estratégicos del Perfil

Para evitar la dispersión de marca personal ante los reclutadores, el discurso y el diseño técnico del proyecto se concentran exclusivamente en **tres pilares**:

```
                       ┌──────────────────────────────────────┐
                       │            DATA SENTINEL             │
                       └──────────────────┬───────────────────┘
                                          │
         ┌────────────────────────────────┼────────────────────────────────┐
         ▼                                ▼                                ▼
┌──────────────────┐             ┌──────────────────┐             ┌──────────────────┐
│  DATABASE REL.   │             │ SECURITY & GRC   │             │ DATA INTEGRITY   │
│   (Foco: DBA)    │             │ (Foco: Security) │             │ (Foco: Analytics)│
└──────────────────┘             └──────────────────┘             └──────────────────┘
```

1. **Database Reliability (DBA)**: Diseño de bases de datos seguras, integridad referencial estricta, control de migraciones versionadas (Alembic), e indexación avanzada para logs volumétricos.
2. **Information Security & GRC**: Anonimización, criptografía en base de datos (AES/pgcrypto), e inmutabilidad de registros bajo estándares NIST SP 800-53 mediante triggers y encadenamiento criptográfico.
3. **Data Integrity & Financial Reconciliation**: Pipelines de validación de esquemas (Pydantic/Great Expectations) y conciliación automatizada de transacciones operativas versus facturas con balance contable y scoring de riesgo.

---

## 2. Ciclo de Vida del Dato en el Pipeline

El flujo de procesamiento asegura que los datos crudos no toquen las tablas de producción antes de ser validados:

```
[Inbound File] ──► (FastAPI Async) ──► [1. RAW Layer] ──► (Validation & Masking) 
                                                                │
                                                                ▼
[3. AUDIT Log] ◄── [Reconciliation] ◄── [ML Scoring] ◄── [2. CANONICAL Layer]
```

1. **RAW Layer (Staging)**: Ingesta asíncrona del payload crudo (`UploadFile`). Se genera un `correlation_id` para trazabilidad.
2. **CANONICAL Layer (Validated & Masked)**: Aplicación de reglas de calidad. La información sensible se procesa en el módulo de seguridad:
   * **Hash Irreversible (SHA256)**: Identificadores únicos de negocio (ej. RFC/Tax ID del proveedor para cruces).
   * **Masking Parcial**: Visualización básica (ej. `j***@domain.com`).
   * **Cifrado Reversible (AES-256 via pgcrypto)**: Datos que requieren descifrado operativo posterior (ej. Número de cuenta de transferencia).
3. **RECONCILED Layer**: Cruzamiento de transacciones bancarias contra facturas (`invoices`). Las diferencias menores a la tolerancia configurada se concilian; los desfases mayores se marcan como discrepancias.

---

## 3. Esquema de Base de Datos PostgreSQL (Refinado)

Ejecuta este DDL en PostgreSQL para establecer el almacenamiento seguro con encadenamiento criptográfico e inmutabilidad de logs:

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. TABLA MAESTRA: PROVEEDORES
CREATE TABLE vendors (
    vendor_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_name VARCHAR(255) NOT NULL,
    tax_id_hash VARCHAR(64) NOT NULL UNIQUE,          -- SHA256 irreversible
    contact_email_masked VARCHAR(255) NOT NULL,       -- Enmascarado en ingesta
    bank_account_encrypted BYTEA NOT NULL,             -- Cifrado simétrico AES
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_vendor_status CHECK (status IN ('ACTIVE', 'SUSPENDED', 'INACTIVE'))
);

-- 2. TABLA MAESTRA: FACTURAS DE PROVEEDORES
CREATE TABLE invoices (
    invoice_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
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

-- 3. TABLA TRANSACCIONAL (CANONICAL)
CREATE TABLE transactions (
    transaction_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID NOT NULL REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
    reference_number VARCHAR(100) NOT NULL UNIQUE,
    amount NUMERIC(15, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    transaction_date TIMESTAMP WITH TIME ZONE NOT NULL,
    risk_score NUMERIC(5, 2) DEFAULT 0.00,
    anomaly_status VARCHAR(50) NOT NULL DEFAULT 'NORMAL',
    correlation_id UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_trans_amount CHECK (amount > 0),
    CONSTRAINT chk_trans_risk CHECK (risk_score >= 0.00 AND risk_score <= 100.00),
    CONSTRAINT chk_trans_anomaly CHECK (anomaly_status IN ('NORMAL', 'SUSPICIOUS', 'CONFIRMED_FRAUD'))
);

-- 4. CONTROL DE CONCILIACIONES
CREATE TABLE reconciliation_runs (
    run_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    total_processed INT NOT NULL DEFAULT 0,
    matched_records INT NOT NULL DEFAULT 0,
    unmatched_records INT NOT NULL DEFAULT 0,
    total_variance NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING'
);

-- 5. LEDGER CRIPTOGRÁFICO DE AUDITORÍA (AUDIT_LOGS)
-- Implementa un hash-chaining (cada log contiene el hash del log anterior)
CREATE TABLE audit_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    payload_hash VARCHAR(64) NOT NULL,
    previous_log_hash VARCHAR(64),                    -- Enlace criptográfico
    current_log_hash VARCHAR(64) NOT NULL,             -- Hash acumulado del registro
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ========================================================================
-- ÍNDICES AVANZADOS DE BÚSQUEDA Y FILTRADO
-- ========================================================================
CREATE INDEX idx_invoices_lookup ON invoices(vendor_id, invoice_date, status);
CREATE INDEX idx_transactions_risk ON transactions(risk_score) WHERE risk_score > 70.00;
CREATE INDEX idx_audit_chain ON audit_logs(created_at, current_log_hash);

-- ========================================================================
-- INMUTABILIDAD OPERATIVA: TRIGGER DE BASE DE DATOS
-- ========================================================================
CREATE OR REPLACE FUNCTION prevent_audit_alteration()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Audit log entry is immutable. Modifications are strictly prohibited.';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_immutable
BEFORE UPDATE OR DELETE ON audit_logs
FOR EACH ROW EXECUTE FUNCTION prevent_audit_alteration();
```

---

## 4. Diseño del API y Contratos de Datos (FastAPI)

### A. Ingesta Asíncrona (`POST /api/v1/upload`)
* **Rendimiento de Producción**: El archivo se recibe y se procesa asíncronamente mediante `BackgroundTasks` de FastAPI para evitar timeouts.
* **Request (Multipart Form-Data)**:
  * `file`: Archivo CSV / JSON.
* **Response (JSON)**:
  ```json
  {
    "batch_id": "9f11f4d9-ef2b-4029-9ba7-d7d8e8b2b938",
    "status": "PROCESSING",
    "correlation_id": "8a4b2c1d-11ef-22ef-33ef-44ef55ef66ef",
    "received_at": "2026-07-06T18:40:00Z"
  }
  ```

### B. Conciliación con Reglas Dinámicas (`POST /api/v1/reconcile`)
* **Request (JSON)**:
  ```json
  {
    "run_id": "8a4b2c1d-11ef-22ef-33ef-44ef55ef66ef",
    "tolerance_percent": 0.50,
    "allow_cross_currency": false
  }
  ```
* **Response (JSON)**:
  ```json
  {
    "run_id": "8a4b2c1d-11ef-22ef-33ef-44ef55ef66ef",
    "status": "COMPLETED",
    "variance_detected_usd": 120.45,
    "records_reconciled": 148,
    "records_flagged": 2
  }
  ```

### C. Consulta Explicable de Anomalías (`GET /api/v1/anomalies`)
* **Response (JSON)**:
  ```json
  {
    "anomalies": [
      {
        "transaction_id": "c7a8b9d0-1e2f-3a4b-5c6d-7e8f9a0b1c2d",
        "vendor_name": "Aero Cargo Services Inc.",
        "risk_score": 89.50,
        "features": {
          "volume_spike_zscore": 3.42,
          "is_out_of_hours": true,
          "has_valid_po": false
        },
        "explainability": "The transaction amount deviates by 3.42 standard deviations from the historical average and lacks a matching purchase order."
      }
    ]
  }
  ```

---

## 5. Hitos de Desarrollo y Entregables (Milestones)

### Hito 1: Infraestructura y DB Versionada (DBA Core)
* **Entregables**:
  * Contenedor Docker con PostgreSQL y extensión `pgcrypto` cargada.
  * Migraciones iniciales controladas con Alembic (`alembic upgrade head`).
  * Pruebas de base de datos que validen el trigger de inmutabilidad (debe fallar al intentar modificar un registro de log).

### Hito 2: Ingesta Segura y Masking (GRC Core)
* **Entregables**:
  * Endpoints FastAPI de subida asíncrona.
  * Módulo de seguridad criptográfica con tests de hash irreversible, enmascaramiento e inicialización de claves AES para encriptación reversible.

### Hito 3: Algoritmo de Conciliación y Hash-Chaining (Finance & Data Integrity)
* **Entregables**:
  * Algoritmo de conciliación contable (cálculo de varianzas y marcas de control).
  * Algoritmo de encadenamiento de logs (hash acumulado del log anterior + payload).
  * Suite de tests de integración para casos de reconciliación exitosos y con discrepancias.

### Hito 4: Modelo de Anomalías y Visualización (Data Science / BI)
* **Entregables**:
  * Integración del microservicio de ML (Scikit-Learn Isolation Forest) y endpoint de anomalies.
  * Exportador de reportes Excel estructurados con formateo condicional de discrepancias.
  * Dashboard básico de Tableau/Power BI cargado en el README.
