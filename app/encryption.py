from cryptography.fernet import Fernet
import os
from .config import settings

def load_or_create_key(path: str) -> bytes:
    """Load Fernet key from file, or generate and save a new one."""
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    # Ensure directory exists
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(key)
    return key

# Initialize Fernet
_key = load_or_create_key(settings.ENCRYPTION_KEY_PATH)
fernet = Fernet(_key)

def encrypt(plaintext: str) -> str:
    """Encrypt string, return base64-encoded ciphertext."""
    if not plaintext:
        return ""
    return fernet.encrypt(plaintext.encode()).decode()

def decrypt(ciphertext: str) -> str:
    """Decrypt base64-encoded ciphertext, return plaintext."""
    if not ciphertext:
        return ""
    return fernet.decrypt(ciphertext.encode()).decode()
