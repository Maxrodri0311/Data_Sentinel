import uuid
from sqlalchemy import Column, String, Numeric, DateTime, Date, ForeignKey, LargeBinary, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.infrastructure.db.database import Base

class Vendor(Base):
    __tablename__ = "vendors"

    vendor_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vendor_name = Column(String(255), nullable=False)
    tax_id_hash = Column(String(64), nullable=False, unique=True)
    contact_email_masked = Column(String(255), nullable=False)
    bank_account_encrypted = Column(LargeBinary, nullable=False)
    status = Column(String(50), nullable=False, default="ACTIVE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    invoices = relationship("Invoice", back_populates="vendor")
    transactions = relationship("Transaction", back_populates="vendor")

class Invoice(Base):
    __tablename__ = "invoices"

    invoice_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vendor_id = Column(UUID(as_uuid=True), ForeignKey("vendors.vendor_id", ondelete="RESTRICT"), nullable=False)
    invoice_number = Column(String(100), nullable=False)
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    status = Column(String(50), nullable=False, default="UNPAID")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="invoices")

class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vendor_id = Column(UUID(as_uuid=True), ForeignKey("vendors.vendor_id", ondelete="RESTRICT"), nullable=False)
    reference_number = Column(String(100), nullable=False, unique=True)
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    transaction_date = Column(DateTime(timezone=True), nullable=False)
    risk_score = Column(Numeric(5, 2), default=0.00)
    anomaly_status = Column(String(50), nullable=False, default="NORMAL")
    correlation_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="transactions")

class ReconciliationRun(Base):
    __tablename__ = "reconciliation_runs"

    run_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    total_processed = Column(Numeric, nullable=False, default=0)
    matched_records = Column(Numeric, nullable=False, default=0)
    unmatched_records = Column(Numeric, nullable=False, default=0)
    total_variance = Column(Numeric(15, 2), nullable=False, default=0.00)
    status = Column(String(50), nullable=False, default="PENDING")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    __table_args__ = {'postgresql_partition_by': 'RANGE (created_at)'}

    log_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_type = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    payload_hash = Column(String(64), nullable=False)
    previous_log_hash = Column(String(64), nullable=True)
    current_log_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), primary_key=True, server_default=func.now())
