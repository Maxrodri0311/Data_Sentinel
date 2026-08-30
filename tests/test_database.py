import pytest
import uuid
from sqlalchemy import text
from app.infrastructure.db.database import SessionLocal, engine

def is_db_available():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False

db_required = pytest.mark.skipif(not is_db_available(), reason="PostgreSQL database is not available")

@pytest.fixture(scope="function")
def db_session():
    db = SessionLocal()
    try:
        db.execute(text("ALTER TABLE audit_logs DISABLE TRIGGER trg_audit_immutable;"))
        db.execute(text("TRUNCATE TABLE audit_logs, invoices, transactions, vendors CASCADE;"))
        db.execute(text("ALTER TABLE audit_logs ENABLE TRIGGER trg_audit_immutable;"))
        db.commit()
        yield db
    finally:
        try:
            db.execute(text("ALTER TABLE audit_logs DISABLE TRIGGER trg_audit_immutable;"))
            db.execute(text("TRUNCATE TABLE audit_logs, invoices, transactions, vendors CASCADE;"))
            db.execute(text("ALTER TABLE audit_logs ENABLE TRIGGER trg_audit_immutable;"))
            db.commit()
        except Exception:
            pass
        db.close()

@db_required
def test_database_connection(db_session):
    result = db_session.execute(text("SELECT 1")).scalar()
    assert result == 1

@db_required
def test_vendor_status_constraint(db_session):
    invalid_vendor_sql = text("""
        INSERT INTO vendors (vendor_name, tax_id_hash, contact_email_masked, bank_account_encrypted, status)
        VALUES ('Test Vendor', 'hash123', 'test@email.com', '\\x010203', 'INVALID_STATUS');
    """)
    with pytest.raises(Exception):
        db_session.execute(invalid_vendor_sql)
        db_session.commit()
    db_session.rollback()

@db_required
def test_audit_logs_immutable_trigger(db_session):
    log_id = uuid.uuid4()
    entity_id = uuid.uuid4()
    
    insert_log_sql = text("""
        INSERT INTO audit_logs (log_id, event_type, entity_type, entity_id, payload_hash, current_log_hash)
        VALUES (:log_id, 'TEST_EVENT', 'TRANSACTION', :entity_id, 'payloadhash', 'currenthash');
    """)
    db_session.execute(insert_log_sql, {"log_id": log_id, "entity_id": entity_id})
    db_session.commit()
    
    update_log_sql = text("UPDATE audit_logs SET event_type = 'UPDATED_EVENT' WHERE log_id = :log_id;")
    with pytest.raises(Exception) as exc_info:
        db_session.execute(update_log_sql, {"log_id": log_id})
        db_session.commit()
    assert "Audit log entry is immutable" in str(exc_info.value)
    db_session.rollback()

    delete_log_sql = text("DELETE FROM audit_logs WHERE log_id = :log_id;")
    with pytest.raises(Exception) as exc_info:
        db_session.execute(delete_log_sql, {"log_id": log_id})
        db_session.commit()
    assert "Audit log entry is immutable" in str(exc_info.value)
    db_session.rollback()
