from typing import List, Dict, Any

def reconcile_transactions(
    transactions: List[Dict[str, Any]], 
    invoices: List[Dict[str, Any]], 
    tolerance_percent: float = 0.5,
    allow_cross_currency: bool = False
) -> Dict[str, Any]:
    """
    Core algorithm for financial reconciliation.
    Matches transactions against invoices by vendor_id.
    Validates if amounts match within the tolerance percentage.
    """
    total_processed = len(transactions)
    matched_records = 0
    unmatched_records = 0
    total_variance_usd = 0.0
    
    # Map invoices by vendor_id for O(1) lookup
    invoices_by_vendor = {}
    for inv in invoices:
        invoices_by_vendor[str(inv["vendor_id"])] = inv
        
    results = []

    for tx in transactions:
        vendor_id = str(tx["vendor_id"])
        tx_amount = float(tx["amount"])
        tx_curr = tx.get("currency", "USD")
        
        invoice = invoices_by_vendor.get(vendor_id)
        
        if not invoice:
            unmatched_records += 1
            results.append({"transaction_id": tx.get("transaction_id"), "status": "NO_INVOICE_FOUND"})
            continue
            
        inv_amount = float(invoice["amount"])
        inv_curr = invoice.get("currency", "USD")
        
        if not allow_cross_currency and tx_curr != inv_curr:
            unmatched_records += 1
            results.append({"transaction_id": tx.get("transaction_id"), "status": "CURRENCY_MISMATCH"})
            continue
            
        # Check variance
        variance = abs(tx_amount - inv_amount)
        max_allowed_variance = inv_amount * (tolerance_percent / 100.0)
        
        if variance <= max_allowed_variance:
            matched_records += 1
            results.append({
                "transaction_id": tx.get("transaction_id"), 
                "status": "RECONCILED", 
                "variance": variance
            })
            if tx_curr == "USD":
                total_variance_usd += variance
        else:
            unmatched_records += 1
            results.append({
                "transaction_id": tx.get("transaction_id"), 
                "status": "VARIANCE_TOO_HIGH", 
                "variance": variance
            })
            if tx_curr == "USD":
                total_variance_usd += variance

    return {
        "total_processed": total_processed,
        "matched_records": matched_records,
        "unmatched_records": unmatched_records,
        "total_variance_usd": round(total_variance_usd, 2),
        "details": results
    }
