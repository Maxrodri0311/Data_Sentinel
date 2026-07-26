import pytest
from app.infrastructure.security.encryption import (
    mask_email, 
    hash_tax_id, 
    encrypt_bank_account, 
    decrypt_bank_account
)

def test_mask_email():
    assert mask_email("john.doe@example.com") == "j******e@example.com"
    assert mask_email("a@example.com") == "*@example.com"
    assert mask_email("ab@example.com") == "**@example.com"
    assert mask_email("invalidemail") == "invalidemail"
    assert mask_email(None) == None

def test_hash_tax_id():
    tax_id = "US-123456789"
    hash1 = hash_tax_id(tax_id)
    hash2 = hash_tax_id(tax_id)
    
    assert hash1 == hash2, "Hashing with static salt should be deterministic"
    assert hash1 != tax_id, "Hash must obfuscate the input"
    assert len(hash1) == 64, "SHA-256 hex digest should be 64 characters long"

def test_encrypt_decrypt_bank_account():
    account = "001928374656"
    encrypted = encrypt_bank_account(account)
    
    assert isinstance(encrypted, bytes), "Encrypted output must be bytes"
    assert encrypted != account.encode(), "Encrypted output must not be plaintext"
    
    decrypted = decrypt_bank_account(encrypted)
    assert decrypted == account, "Decrypted value must match original account"

def test_decrypt_invalid_token():
    invalid_token = bytes([1]) + b"thisisnotavalidtokenwith12bytesnonce"
    with pytest.raises(ValueError, match="Decryption failed"):
        decrypt_bank_account(invalid_token)
