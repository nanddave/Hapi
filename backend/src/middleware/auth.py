"""
Authentication middleware for API key validation.
"""

from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional

from src.config.database import get_db
from src.services.user_service import UserService
from src.utils import verify_api_key_format
from src.models.user import User
from loguru import logger


# HTTP Bearer token security scheme
security = HTTPBearer()


async def get_api_key_from_header(request: Request) -> Optional[str]:
    """
    Extract API key from request headers.

    Looks for X-API-Key header.

    Args:
        request: FastAPI request object

    Returns:
        API key string or None
    """
    api_key = request.headers.get("X-API-Key") or request.headers.get("x-api-key")
    return api_key


async def verify_api_key_dependency(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to verify API key and return user.

    Use this in route dependencies to protect endpoints with API key authentication.

    Args:
        request: FastAPI request
        db: Database session

    Returns:
        User object

    Raises:
        HTTPException: If API key is invalid or missing
    """
    api_key = await get_api_key_from_header(request)

    if not api_key:
        logger.warning("API request without API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required. Include X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # Verify format
    if not verify_api_key_format(api_key):
        logger.warning(f"Invalid API key format: {api_key[:20]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key format",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # Verify key exists and get user
    user = UserService.get_user_by_api_key(db, api_key)

    if not user:
        logger.warning(f"API request with non-existent API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    logger.info(f"API request authenticated for user: {user.email}")
    return user


async def get_optional_user(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Optional authentication - returns user if API key is provided, None otherwise.

    Use this for endpoints that can work with or without authentication.

    Args:
        request: FastAPI request
        db: Database session

    Returns:
        User object or None
    """
    api_key = await get_api_key_from_header(request)

    if not api_key:
        return None

    if not verify_api_key_format(api_key):
        return None

    user = UserService.get_user_by_api_key(db, api_key)
    return user


async def verify_jwt_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to verify JWT token from Authorization header.

    Use this for endpoints that require JWT authentication.

    Args:
        credentials: HTTP Bearer credentials
        db: Database session

    Returns:
        User object

    Raises:
        HTTPException: If token is invalid or user not found
    """
    from src.utils import verify_token

    token = credentials.credentials
    user_id = verify_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = UserService.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


# Convenience aliases
RequireAPIKey = verify_api_key_dependency
OptionalUser = get_optional_user
RequireJWT = verify_jwt_token
