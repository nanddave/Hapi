"""
Connector management API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from loguru import logger

from src.config.database import get_db
from src.config.redis_client import RedisClient
from src.models.user import User
from src.services.connector_service import ConnectorService
from src.middleware.auth import verify_api_key_dependency, verify_jwt_token
from src.utils.oauth import (
    GoogleOAuthHandler,
    SlackOAuthHandler,
    generate_oauth_state,
    store_oauth_state,
    verify_oauth_state
)
from src.connectors.base import ConnectorType


router = APIRouter()


# ==================== SCHEMAS ====================

class OAuthInitiateRequest(BaseModel):
    """Request to initiate OAuth flow."""
    connector_type: str  # gmail, slack, sheets


class OAuthInitiateResponse(BaseModel):
    """Response with OAuth URL."""
    authorization_url: str
    state: str


class ConnectorResponse(BaseModel):
    """Connector response."""
    id: str
    connector_type: str
    status: str
    connected_at: str
    last_checked: Optional[str]


class ConnectorListResponse(BaseModel):
    """List of connectors."""
    success: bool
    count: int
    connectors: List[ConnectorResponse]


class ConnectorActionResponse(BaseModel):
    """Connector action response."""
    id: str
    action_name: str
    enabled: bool


class ConnectorActionsResponse(BaseModel):
    """List of connector actions."""
    success: bool
    connector_id: str
    actions: List[ConnectorActionResponse]


class EnableActionRequest(BaseModel):
    """Request to enable/disable an action."""
    action_name: str


class TestConnectionResponse(BaseModel):
    """Connection test response."""
    success: bool
    is_valid: bool
    error: Optional[str]


class ExecuteActionRequest(BaseModel):
    """Request to execute an action."""
    action_name: str
    parameters: dict


class ExecuteActionResponse(BaseModel):
    """Action execution response."""
    success: bool
    result: Optional[dict]
    error: Optional[str]


class AvailableActionsResponse(BaseModel):
    """Available actions for a connector."""
    success: bool
    connector_type: str
    actions: List[dict]


# ==================== OAUTH ENDPOINTS ====================

@router.post("/oauth/initiate", response_model=OAuthInitiateResponse)
async def initiate_oauth(
    request: OAuthInitiateRequest,
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    Initiate OAuth flow for a connector.

    Returns authorization URL for user to visit.
    """
    try:
        connector_type = request.connector_type.lower()

        # Validate connector type
        if connector_type not in ['gmail', 'slack', 'sheets']:
            raise HTTPException(status_code=400, detail="Invalid connector type")

        # Generate state
        state = generate_oauth_state()

        # Store state in Redis
        redis_client = RedisClient()
        await redis_client.connect()
        store_oauth_state(state, str(current_user.id), connector_type, redis_client)

        # Create authorization URL
        if connector_type in ['gmail', 'sheets']:
            auth_url, state = GoogleOAuthHandler.create_authorization_url(connector_type, state)
        elif connector_type == 'slack':
            auth_url, state = SlackOAuthHandler.create_authorization_url(state)
        else:
            raise HTTPException(status_code=400, detail="Unsupported connector type")

        logger.info(f"OAuth initiated for {connector_type} by user {current_user.id}")

        return OAuthInitiateResponse(
            authorization_url=auth_url,
            state=state
        )

    except Exception as e:
        logger.error(f"Failed to initiate OAuth: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/oauth/callback")
async def oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    OAuth callback endpoint.

    Handles the redirect from OAuth provider.
    """
    try:
        # Verify state
        redis_client = RedisClient()
        await redis_client.connect()
        state_data = verify_oauth_state(state, redis_client)

        if not state_data:
            raise HTTPException(status_code=400, detail="Invalid or expired state")

        user_id = state_data['user_id']
        connector_type = state_data['connector_type']

        # Exchange code for token
        if connector_type in ['gmail', 'sheets']:
            credentials = GoogleOAuthHandler.exchange_code_for_token(code)
        elif connector_type == 'slack':
            credentials = SlackOAuthHandler.exchange_code_for_token(code)
        else:
            raise HTTPException(status_code=400, detail="Unsupported connector type")

        # Create connector in database
        connector, error = ConnectorService.create_connector(
            db=db,
            user_id=user_id,
            connector_type=connector_type,
            credentials=credentials
        )

        if error:
            raise HTTPException(status_code=400, detail=error)

        # Test connection
        is_valid, test_error = await ConnectorService.test_connector_connection(db, str(connector.id))

        logger.info(f"OAuth callback processed for {connector_type}, user {user_id}")

        # Return success page (in real app, redirect to frontend)
        return {
            "success": True,
            "message": f"{connector_type.title()} connector added successfully",
            "connector_id": str(connector.id),
            "connection_valid": is_valid,
            "redirect_url": f"{frontend_url}/connectors?success=true&type={connector_type}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"OAuth callback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== CONNECTOR MANAGEMENT ENDPOINTS ====================

@router.get("/connectors", response_model=ConnectorListResponse)
async def list_connectors(
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    List all connectors for the current user.
    """
    try:
        connectors = ConnectorService.get_user_connectors(db, str(current_user.id))

        connector_list = [
            ConnectorResponse(
                id=str(conn.id),
                connector_type=conn.connector_type,
                status=conn.status,
                connected_at=conn.connected_at.isoformat(),
                last_checked=conn.last_checked.isoformat() if conn.last_checked else None
            )
            for conn in connectors
        ]

        return ConnectorListResponse(
            success=True,
            count=len(connector_list),
            connectors=connector_list
        )

    except Exception as e:
        logger.error(f"Failed to list connectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/connectors/{connector_id}")
async def get_connector(
    connector_id: str,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Get a specific connector.
    """
    try:
        connector = ConnectorService.get_connector(db, connector_id)

        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        # Verify ownership
        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        return ConnectorResponse(
            id=str(connector.id),
            connector_type=connector.connector_type,
            status=connector.status,
            connected_at=connector.connected_at.isoformat(),
            last_checked=connector.last_checked.isoformat() if connector.last_checked else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get connector: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/connectors/{connector_id}")
async def delete_connector(
    connector_id: str,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Delete a connector.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Delete connector
        success, error = ConnectorService.delete_connector(db, connector_id)

        if not success:
            raise HTTPException(status_code=400, detail=error)

        return {"success": True, "message": "Connector deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete connector: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connectors/{connector_id}/test", response_model=TestConnectionResponse)
async def test_connector(
    connector_id: str,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Test a connector connection.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Test connection
        is_valid, error = await ConnectorService.test_connector_connection(db, connector_id)

        return TestConnectionResponse(
            success=True,
            is_valid=is_valid,
            error=error
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to test connector: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ACTION MANAGEMENT ENDPOINTS ====================

@router.get("/connectors/{connector_id}/actions", response_model=ConnectorActionsResponse)
async def list_connector_actions(
    connector_id: str,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    List all actions for a connector.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Get actions
        actions = ConnectorService.get_connector_actions(db, connector_id)

        action_list = [
            ConnectorActionResponse(
                id=str(action.id),
                action_name=action.action_name,
                enabled=action.enabled
            )
            for action in actions
        ]

        return ConnectorActionsResponse(
            success=True,
            connector_id=connector_id,
            actions=action_list
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to list actions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connectors/{connector_id}/actions/enable")
async def enable_action(
    connector_id: str,
    request: EnableActionRequest,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Enable an action for a connector.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Enable action
        success, error = ConnectorService.enable_action(
            db, connector_id, request.action_name
        )

        if not success:
            raise HTTPException(status_code=400, detail=error)

        return {"success": True, "message": f"Action '{request.action_name}' enabled"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to enable action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/connectors/{connector_id}/actions/disable")
async def disable_action(
    connector_id: str,
    request: EnableActionRequest,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Disable an action for a connector.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Disable action
        success, error = ConnectorService.disable_action(
            db, connector_id, request.action_name
        )

        if not success:
            raise HTTPException(status_code=400, detail=error)

        return {"success": True, "message": f"Action '{request.action_name}' disabled"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to disable action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/connectors/{connector_id}/available-actions", response_model=AvailableActionsResponse)
async def get_available_actions(
    connector_id: str,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Get all available actions for a connector (with parameter info).
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Create connector instance to get actions
        from src.connectors.factory import ConnectorFactory

        connector_instance = ConnectorFactory.create_connector(
            ConnectorType(connector.connector_type),
            str(connector.user_id),
            connector.credentials
        )

        if not connector_instance:
            raise HTTPException(status_code=500, detail="Failed to create connector instance")

        # Get all actions info
        actions_info = connector_instance.get_all_actions_info()

        return AvailableActionsResponse(
            success=True,
            connector_type=connector.connector_type,
            actions=actions_info
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get available actions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ACTION EXECUTION ENDPOINT ====================

@router.post("/connectors/{connector_id}/execute", response_model=ExecuteActionResponse)
async def execute_action(
    connector_id: str,
    request: ExecuteActionRequest,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Execute an action on a connector.
    """
    try:
        # Verify ownership
        connector = ConnectorService.get_connector(db, connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")

        if str(connector.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        # Create connector instance
        from src.connectors.factory import ConnectorFactory

        connector_instance = ConnectorFactory.create_connector(
            ConnectorType(connector.connector_type),
            str(connector.user_id),
            connector.credentials
        )

        if not connector_instance:
            raise HTTPException(status_code=500, detail="Failed to create connector instance")

        # Connect
        success, error = await connector_instance.connect()
        if not success:
            raise HTTPException(status_code=400, detail=f"Connection failed: {error}")

        # Execute action
        result = await connector_instance.execute_action(
            request.action_name,
            request.parameters
        )

        # Disconnect
        await connector_instance.disconnect()

        return ExecuteActionResponse(
            success=True,
            result=result,
            error=None
        )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to execute action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Note: frontend_url should be imported from settings
# For now, using a placeholder
frontend_url = "http://localhost:3000"
