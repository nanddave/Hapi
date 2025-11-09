"""
Encryption utilities for sensitive data storage.
"""

import json
import base64
from cryptography.fernet import Fernet
from src.config.settings import settings


# Create Fernet cipher using encryption key
def _get_cipher():
    """Get Fernet cipher instance."""
    # Ensure key is base64 encoded
    key = base64.urlsafe_b64encode(settings.encryption_key.encode()[:32].ljust(32, b'0'))
    return Fernet(key)


def encrypt_data(data: dict) -> str:
    """
    Encrypt a dictionary to a string.

    Args:
        data: Dictionary to encrypt

    Returns:
        Encrypted string
    """
    cipher = _get_cipher()
    json_data = json.dumps(data)
    encrypted = cipher.encrypt(json_data.encode())
    return encrypted.decode()


def decrypt_data(encrypted_str: str) -> dict:
    """
    Decrypt a string back to a dictionary.

    Args:
        encrypted_str: Encrypted string

    Returns:
        Decrypted dictionary

    Raises:
        ValueError: If decryption fails
    """
    try:
        cipher = _get_cipher()
        decrypted = cipher.decrypt(encrypted_str.encode())
        return json.loads(decrypted.decode())
    except Exception as e:
        raise ValueError(f"Failed to decrypt data: {e}")


def encrypt_credentials(credentials: dict) -> str:
    """
    Encrypt connector credentials for storage.

    Args:
        credentials: Credentials dictionary (OAuth tokens, DB connection strings, etc.)

    Returns:
        Encrypted credentials string
    """
    return encrypt_data(credentials)


def decrypt_credentials(encrypted_credentials: str) -> dict:
    """
    Decrypt connector credentials from storage.

    Args:
        encrypted_credentials: Encrypted credentials string

    Returns:
        Decrypted credentials dictionary
    """
    return decrypt_data(encrypted_credentials)
