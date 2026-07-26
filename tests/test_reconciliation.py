from app.application.use_cases.reconciliation import reconcile_transactions
from app.infrastructure.logging.audit import generate_audit_hash, GENESIS_HASH

def test_reconcile_exact_match():
    tx = [{"transaction_id": "1", "vendor_id": "v1", "amount": 100.0, "currency": "USD"}]
    inv = [{"invoice_id": "i1", "vendor_id": "v1", "amount": 100.0, "currency": "USD"}]
    
    result = reconcile_transactions(tx, inv, tolerance_percent=0.5)
    assert result["matched_records"] == 1
    assert result["unmatched_records"] == 0
    assert result["total_variance_usd"] == 0.0

def test_reconcile_within_tolerance():
    tx = [{"transaction_id": "1", "vendor_id": "v1", "amount": 100.5, "currency": "USD"}]
    inv = [{"invoice_id": "i1", "vendor_id": "v1", "amount": 100.0, "currency": "USD"}]
    
    # 0.5 difference is exactly 0.5% of 100.0, so it should match
    result = reconcile_transactions(tx, inv, tolerance_percent=0.5)
    assert result["matched_records"] == 1
    assert result["unmatched_records"] == 0
    assert result["total_variance_usd"] == 0.5

def test_reconcile_outside_tolerance():
    tx = [{"transaction_id": "1", "vendor_id": "v1", "amount": 101.0, "currency": "USD"}]
    inv = [{"invoice_id": "i1", "vendor_id": "v1", "amount": 100.0, "currency": "USD"}]
    
    # 1.0 difference is 1.0% which is > 0.5% tolerance
    result = reconcile_transactions(tx, inv, tolerance_percent=0.5)
    assert result["matched_records"] == 0
    assert result["unmatched_records"] == 1
    assert result["total_variance_usd"] == 1.0

def test_audit_hash_chaining():
    payload1 = {"event": "login", "user": "admin"}
    payload2 = {"event": "update", "user": "admin"}
    
    hash1 = generate_audit_hash(payload1) # Uses genesis hash implicitly
    hash2 = generate_audit_hash(payload2, previous_hash=hash1)
    
    # Verify deterministic behavior
    assert generate_audit_hash(payload1, previous_hash=GENESIS_HASH) == hash1
    assert generate_audit_hash(payload2, previous_hash=hash1) == hash2
    
    # Tampering check
    tampered_hash1 = generate_audit_hash({"event": "login", "user": "hacker"})
    tampered_hash2 = generate_audit_hash(payload2, previous_hash=tampered_hash1)
    assert tampered_hash2 != hash2
