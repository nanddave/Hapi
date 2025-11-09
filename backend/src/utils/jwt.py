"""
JWT token creation and validation utilities.
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
from jose import JWTError, jwt
from src.config.settings import settings


def create_access_token(data: Dict[str, any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.jwt_expiration_days)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm
    )

    return encoded_jwt


def decode_access_token(token: str) -> Optional[Dict]:
    """
    Decode and validate a JWT token.

    Args:
        token: JWT token string

    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        return None


def create_user_token(user_id: str, email: str) -> str:
    """
    Create a JWT token for a user.

    Args:
        user_id: User's UUID as string
        email: User's email

    Returns:
        JWT token string
    """
    token_data = {
        "sub": user_id,
        "email": email,
        "type": "access"
    }

    return create_access_token(token_data)


def verify_token(token: str) -> Optional[str]:
    """
    Verify a JWT token and extract user ID.

    Args:
        token: JWT token string

    Returns:
        User ID if valid, None otherwise
    """
    payload = decode_access_token(token)

    if payload is None:
        return None

    user_id: str = payload.get("sub")
    return user_id
