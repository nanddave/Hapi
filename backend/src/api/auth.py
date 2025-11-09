"""
Authentication API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.services.user_service import UserService
from src.api.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    MessageResponse,
    APIKeyResponse,
)
from src.utils import verify_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user account.

    **Request Body:**
    - email: Valid email address
    - password: Minimum 8 characters, must include uppercase, number, and special character

    **Returns:**
    - access_token: JWT token for authentication
    - user: User profile information
    """
    user, error = UserService.create_user(db, request.email, request.password)

    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    # Create access token
    access_token = UserService.create_access_token_for_user(user)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.from_orm(user)
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login with email and password.

    **Request Body:**
    - email: User's email address
    - password: User's password

    **Returns:**
    - access_token: JWT token for authentication
    - user: User profile information
    """
    user, error = UserService.authenticate_user(db, request.email, request.password)

    if error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error
        )

    # Create access token
    access_token = UserService.create_access_token_for_user(user)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.from_orm(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    token: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Get current user profile.

    **Headers Required:**
    - Authorization: Bearer {token}

    **Returns:**
    - User profile information
    """
    user_id = verify_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user = UserService.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse.from_orm(user)


@router.post("/api-key/regenerate", response_model=APIKeyResponse)
async def regenerate_api_key(
    token: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Regenerate API key for the current user.

    **Headers Required:**
    - Authorization: Bearer {token}

    **Returns:**
    - api_key: New API key
    - user_id: User's ID

    **Note:** The old API key will be invalidated immediately.
    """
    user_id = verify_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    new_api_key, error = UserService.regenerate_api_key(db, user_id)

    if error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error
        )

    return APIKeyResponse(
        api_key=new_api_key,
        user_id=user_id
    )


@router.get("/api-key", response_model=APIKeyResponse)
async def get_api_key(
    token: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Get current user's API key.

    **Headers Required:**
    - Authorization: Bearer {token}

    **Returns:**
    - api_key: Current API key
    - user_id: User's ID
    """
    user_id = verify_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user = UserService.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return APIKeyResponse(
        api_key=user.api_key,
        user_id=user_id
    )
