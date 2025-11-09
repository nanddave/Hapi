"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# User Schemas
class UserRegisterRequest(BaseModel):
    """User registration request schema."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserLoginRequest(BaseModel):
    """User login request schema."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema (public data only)."""
    id: str
    email: str
    email_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True  # For Pydantic v2 (was orm_mode in v1)


class TokenResponse(BaseModel):
    """JWT token response schema."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class APIKeyResponse(BaseModel):
    """API key response schema."""
    api_key: str
    user_id: str


class MessageResponse(BaseModel):
    """Generic message response schema."""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Error response schema."""
    success: bool = False
    error: dict


# Connector Schemas
class ConnectorResponse(BaseModel):
    """Connector response schema."""
    id: str
    connector_type: str
    status: str
    connected_at: datetime
    last_checked: Optional[datetime] = None

    class Config:
        from_attributes = True


# Action Schemas
class ActionResponse(BaseModel):
    """Connector action response schema."""
    id: str
    action_name: str
    enabled: bool

    class Config:
        from_attributes = True


# API Execution Schemas
class ExecuteActionRequest(BaseModel):
    """Request schema for executing an action."""
    connector: Optional[str] = None
    action: Optional[str] = None
    params: dict = Field(default_factory=dict)


class APIResponse(BaseModel):
    """Standard API response wrapper."""
    success: bool
    data: Optional[dict] = None
    metadata: Optional[dict] = None
    error: Optional[dict] = None
