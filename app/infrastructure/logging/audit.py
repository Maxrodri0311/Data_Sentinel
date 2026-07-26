import hashlib
import json
from typing import Any

GENESIS_HASH = "0" * 64

def generate_audit_hash(payload: dict[str, Any], previous_hash: str = GENESIS_HASH) -> str:
    """
    Generates an accumulated hash for the audit ledger to ensure immutability.
    SHA256(deterministic_json(payload) + previous_hash)
    """
    # Convert payload to a deterministic JSON string (sorted keys)
    payload_str = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    
    # Concatenate payload string and previous hash
    combined = payload_str + previous_hash
    
    hasher = hashlib.sha256()
    hasher.update(combined.encode('utf-8'))
    
    return hasher.hexdigest()
