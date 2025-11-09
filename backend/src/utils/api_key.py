"""
API key generation and validation utilities.
"""

import secrets
import hashlib
from src.config.settings import settings


def generate_api_key(user_id: str) -> str:
    """
    Generate a unique API key for a user.

    Format: uapi_{user_id}_{random_32_char_string}

    Args:
        user_id: User's UUID as string

    Returns:
        Generated API key string
    """
    # Generate 32 random characters (URL-safe base64)
    random_part = secrets.token_urlsafe(24)  # ~32 chars after encoding

    # Format: uapi_{user_id}_{random}
    api_key = f"uapi_{user_id}_{random_part}"

    return api_key


def hash_api_key(api_key: str) -> str:
    """
    Hash an API key for secure storage.

    Args:
        api_key: Plain API key

    Returns:
        Hashed API key
    """
    salted_key = f"{api_key}{settings.api_key_salt}"
    return hashlib.sha256(salted_key.encode()).hexdigest()


def verify_api_key_format(api_key: str) -> bool:
    """
    Verify if an API key has the correct format.

    Args:
        api_key: API key to verify

    Returns:
        True if format is valid, False otherwise
    """
    if not api_key:
        return False

    # Check if it starts with 'uapi_'
    if not api_key.startswith("uapi_"):
        return False

    # Remove the prefix
    remainder = api_key[5:]  # Remove 'uapi_'

    # Split only on the first underscore to get user_id and random_part
    parts = remainder.split("_", 1)
    if len(parts) != 2:
        return False

    # Verify user_id part is UUID-like (has dashes)
    user_id_part = parts[0]
    if "-" not in user_id_part:
        return False

    # Verify random part exists and has reasonable length
    random_part = parts[1]
    if len(random_part) < 20:
        return False

    return True


def extract_user_id_from_api_key(api_key: str) -> str:
    """
    Extract user ID from API key.

    Args:
        api_key: API key string

    Returns:
        User ID as string

    Raises:
        ValueError: If API key format is invalid
    """
    if not verify_api_key_format(api_key):
        raise ValueError("Invalid API key format")

    # Remove 'uapi_' prefix
    remainder = api_key[5:]

    # Split to get user_id
    parts = remainder.split("_", 1)
    return parts[0]
