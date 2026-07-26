from pydantic import BaseModel
from fastapi import APIRouter
from app.application.use_cases.reconciliation import reconcile_transactions
import uuid

router = APIRouter()

class ReconcileRequest(BaseModel):
    run_id: str
    tolerance_percent: float = 0.50
    allow_cross_currency: bool = False

# Mock database for idempotency checks
PROCESSED_RUNS = set()

@router.post("/")
async def run_reconciliation(req: ReconcileRequest):
    """
    Triggers the reconciliation algorithm.
    Mocking data retrieval for now until DB integration.
    """
    if req.run_id in PROCESSED_RUNS:
        return {
            "run_id": req.run_id,
            "status": "ALREADY_PROCESSED",
            "message": "This reconciliation run was already executed successfully."
        }
    
    # Mock data for demonstration purposes
    vendor_id = str(uuid.uuid4())
    mock_transactions = [
        {"transaction_id": "t1", "vendor_id": vendor_id, "amount": 100.50, "currency": "USD"},
        {"transaction_id": "t2", "vendor_id": str(uuid.uuid4()), "amount": 500.00, "currency": "USD"}
    ]
    mock_invoices = [
        {"invoice_id": "i1", "vendor_id": vendor_id, "amount": 100.00, "currency": "USD"}
    ]
    
    result = reconcile_transactions(
        transactions=mock_transactions,
        invoices=mock_invoices,
        tolerance_percent=req.tolerance_percent,
        allow_cross_currency=req.allow_cross_currency
    )
    
    # Register as processed for idempotency
    PROCESSED_RUNS.add(req.run_id)
    
    return {
        "run_id": req.run_id,
        "status": "COMPLETED",
        "variance_detected_usd": result["total_variance_usd"],
        "records_reconciled": result["matched_records"],
        "records_flagged": result["unmatched_records"],
        "details": result["details"]
    }
