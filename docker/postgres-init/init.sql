-- Habilitar extensión criptográfica
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. TABLA MAESTRA: PROVEEDORES (VENDORS)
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

-- 2. TABLA MAESTRA: FACTURAS DE PROVEEDORES (INVOICES)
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

-- 3. TABLA TRANSACCIONAL (CANONICAL TRANSACTIONS)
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

-- 4. CONTROL DE CONCILIACIONES (RECONCILIATION RUNS)
CREATE TABLE reconciliation_runs (
    run_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    total_processed INT NOT NULL DEFAULT 0,
    matched_records INT NOT NULL DEFAULT 0,
    unmatched_records INT NOT NULL DEFAULT 0,
    total_variance NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING',
    CONSTRAINT chk_run_status CHECK (status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED'))
);

CREATE TABLE audit_logs (
    log_id UUID DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    payload_hash VARCHAR(64) NOT NULL,
    previous_log_hash VARCHAR(64),
    current_log_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (log_id, created_at)
) PARTITION BY RANGE (created_at);

-- Partición por defecto para evitar fallos de inserción
CREATE TABLE audit_logs_default PARTITION OF audit_logs DEFAULT;

-- Ejemplo de partición mensual (Mes en curso)
CREATE TABLE audit_logs_y2026m07 PARTITION OF audit_logs FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');

-- ========================================================================
-- CREACIÓN DE ÍNDICES OPTIMIZADOS (Recomendación Senior DBA)
-- ========================================================================
CREATE INDEX idx_invoices_lookup ON invoices(vendor_id, invoice_date, status);
CREATE INDEX idx_transactions_risk ON transactions(risk_score) WHERE risk_score > 70.00;
CREATE INDEX idx_transactions_correlation ON transactions(correlation_id);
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
