import os
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

# In a real environment, these would be loaded from os.environ
# e.g., os.getenv("STATIC_SALT", "default_salt").encode('utf-8')
STATIC_SALT = b"enterprise_grade_static_salt_for_data_sentinel"

# The AES key must be exactly 32 bytes for AES-256. 
try:
    # Use environment variables for the current key
    _key = os.getenv("ENCRYPTION_KEY", "MTIzNDU2Nzg5MDEyMzQ1Njc4OTAxMjM0NTY3ODkwMTI=") 
    CURRENT_ENCRYPTION_KEY = base64.b64decode(_key)
except Exception:
    CURRENT_ENCRYPTION_KEY = b'12345678901234567890123456789012'

# Key Versioning Registry
# This allows us to rotate keys smoothly. 
# New data is encrypted with CURRENT_KEY_VERSION. 
# Old data is decrypted looking up the version byte in this dictionary.
KEY_VERSIONS = {
    1: AESGCM(CURRENT_ENCRYPTION_KEY),
    # 2: AESGCM(NEW_ENCRYPTION_KEY),
}
CURRENT_KEY_VERSION = 1


def mask_email(email: str) -> str:
    """
    Masks an email address keeping only the first and last character of the local part.
    Example: john.doe@example.com -> j******e@example.com
    """
    if not email or "@" not in email:
        return email
    
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = "*" * len(local)
    else:
        masked_local = f"{local[0]}{'*' * (len(local) - 2)}{local[-1]}"
        
    return f"{masked_local}@{domain}"


def hash_tax_id(tax_id: str) -> str:
    """
    Applies SHA-256 with a static global salt to irreversibly hash a Tax ID.
    Returns the hex digest.
    """
    if not tax_id:
        return ""
    
    hasher = hashlib.sha256()
    hasher.update(STATIC_SALT)
    hasher.update(tax_id.encode('utf-8'))
    return hasher.hexdigest()


def encrypt_bank_account(account: str) -> bytes:
    """
    Encrypts a bank account number using AES-256-GCM.
    Includes a 1-byte version prefix to support Key Rotation.
    Returns: version_byte + nonce + ciphertext
    """
    if not account:
        return b""
    
    # Generate a unique nonce (12 bytes for AESGCM)
    nonce = os.urandom(12)
    
    aesgcm = KEY_VERSIONS[CURRENT_KEY_VERSION]
    ciphertext = aesgcm.encrypt(nonce, account.encode('utf-8'), None)
    
    # Prepend version byte and nonce to ciphertext
    version_byte = bytes([CURRENT_KEY_VERSION])
    return version_byte + nonce + ciphertext


def decrypt_bank_account(token: bytes) -> str:
    """
    Decrypts a bank account token back to the original string.
    Reads the version byte to select the correct decryption key.
    """
    if not token or len(token) < 14: # 1 (version) + 12 (nonce) + at least 1 byte ciphertext
        return ""
        
    version = token[0]
    nonce = token[1:13]
    ciphertext = token[13:]
    
    aesgcm = KEY_VERSIONS.get(version)
    if not aesgcm:
        raise ValueError(f"Decryption failed: Unknown key version {version}")
    
    try:
        decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        return decrypted_bytes.decode('utf-8')
    except InvalidTag:
        raise ValueError("Decryption failed: Integrity check failed.")
