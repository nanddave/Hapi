"""
Unified execute API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Path, Body
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from pydantic import BaseModel
from loguru import logger
from datetime import datetime
import time
import uuid

from src.config.database import get_db
from src.models.user import User
from src.models.log import APILog
from src.services.connector_service import ConnectorService
from src.services.response_transformation import ResponseTransformationService
from src.middleware.auth import verify_api_key_dependency
from src.connectors.base import ConnectorType
from src.connectors.factory import ConnectorFactory


router = APIRouter()


# ==================== SCHEMAS ====================

class ExecuteRequestBody(BaseModel):
    """Request body for execute endpoint."""
    connector_type: str
    action_name: str
    parameters: Dict[str, Any]


class ExecuteResponse(BaseModel):
    """Response from execute endpoint."""
    success: bool
    data: Optional[Dict[str, Any]]
    error: Optional[str]
    execution_time_ms: int


# ==================== HELPER FUNCTIONS ====================

async def execute_action_internal(
    user: User,
    connector_type: str,
    action_name: str,
    parameters: Dict[str, Any],
    db: Session
) -> Dict[str, Any]:
    """
    Internal function to execute an action.

    Args:
        user: User object
        connector_type: Type of connector
        action_name: Action to execute
        parameters: Action parameters
        db: Database session

    Returns:
        Execution result
    """
    start_time = time.time()
    error_msg = None
    status_code = 200
    result = None

    try:
        # Get user's connector
        connector_record = ConnectorService.get_user_connector_by_type(
            db, str(user.id), connector_type
        )

        if not connector_record:
            raise HTTPException(
                status_code=404,
                detail=f"Connector '{connector_type}' not found. Please connect it first."
            )

        # Create connector instance
        connector_instance = ConnectorFactory.create_connector(
            ConnectorType(connector_record.connector_type),
            str(connector_record.user_id),
            connector_record.credentials
        )

        if not connector_instance:
            raise HTTPException(
                status_code=500,
                detail="Failed to create connector instance"
            )

        # Connect
        success, error = await connector_instance.connect()
        if not success:
            status_code = 401
            error_msg = f"Connection failed: {error}"
            raise HTTPException(status_code=401, detail=error_msg)

        # Execute action
        result = await connector_instance.execute_action(action_name, parameters)

        # Disconnect
        await connector_instance.disconnect()

        # Get response transformation config
        config = ResponseTransformationService.get_response_config(
            db, str(user.id), connector_type, action_name
        )

        # Apply transformation if config exists
        if config:
            result = ResponseTransformationService.apply_transformation(result, config)

        logger.info(f"Action '{action_name}' executed successfully for user {user.id}")

    except HTTPException as e:
        status_code = e.status_code
        error_msg = e.detail
        raise
    except ValueError as e:
        status_code = 400
        error_msg = str(e)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        status_code = 500
        error_msg = str(e)
        logger.error(f"Failed to execute action: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Log API call
        execution_time = int((time.time() - start_time) * 1000)

        try:
            log_entry = APILog(
                id=uuid.uuid4(),
                user_id=user.id,
                connector_type=connector_type,
                action_name=action_name,
                request_params=parameters,
                response_data=result,
                status_code=status_code,
                execution_time_ms=execution_time,
                error_code=error_msg if error_msg else None
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log API call: {e}")

    return {
        "success": status_code == 200,
        "data": result,
        "error": error_msg,
        "execution_time_ms": execution_time
    }


# ==================== EXECUTE ENDPOINTS ====================

@router.post("/execute", response_model=ExecuteResponse)
async def execute_action_body(
    request: ExecuteRequestBody,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Execute an action using request body.

    Method 1: Body-based execution
    """
    result = await execute_action_internal(
        current_user,
        request.connector_type,
        request.action_name,
        request.parameters,
        db
    )

    return ExecuteResponse(**result)


@router.post("/execute/{connector_type}/{action_name}", response_model=ExecuteResponse)
async def execute_action_path(
    connector_type: str = Path(..., description="Connector type (gmail, slack, sheets)"),
    action_name: str = Path(..., description="Action name"),
    parameters: Dict[str, Any] = Body(default={}),
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Execute an action using path parameters.

    Method 2: Path-based execution
    """
    result = await execute_action_internal(
        current_user,
        connector_type,
        action_name,
        parameters,
        db
    )

    return ExecuteResponse(**result)


# ==================== RESPONSE CONFIGURATION ENDPOINTS ====================
# NOTE: These must be defined BEFORE the parameterized {action_string} route
# to avoid conflicts with /execute/config being captured as an action_string

class ResponseConfigRequest(BaseModel):
    """Request to configure response transformation."""
    connector_type: str
    action_name: Optional[str] = None
    field_selections: Optional[list] = None
    field_renames: Optional[dict] = None
    transformations: Optional[list] = None


@router.post("/execute/config")
async def configure_response(
    request: ResponseConfigRequest,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Configure response transformation for a connector or action.
    """
    try:
        config = ResponseTransformationService.create_or_update_config(
            db=db,
            user_id=str(current_user.id),
            connector_type=request.connector_type,
            action_name=request.action_name,
            field_selections=request.field_selections,
            field_renames=request.field_renames,
            transformations=request.transformations
        )

        return {
            "success": True,
            "message": "Response configuration saved",
            "config": {
                "connector_type": config.connector_type,
                "action_name": config.action_name,
                "field_selections": config.field_selections,
                "field_renames": config.field_renames,
                "transformations": config.transformations,
            }
        }

    except Exception as e:
        logger.error(f"Failed to configure response: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/execute/config/{connector_type}")
async def get_response_config(
    connector_type: str,
    action_name: Optional[str] = None,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Get response configuration for a connector or action.
    """
    try:
        config = ResponseTransformationService.get_response_config(
            db, str(current_user.id), connector_type, action_name
        )

        if not config:
            return {
                "success": True,
                "message": "No configuration found",
                "config": None
            }

        return {
            "success": True,
            "config": {
                "connector_type": config.connector_type,
                "action_name": config.action_name,
                "field_selections": config.field_selections,
                "field_renames": config.field_renames,
                "transformations": config.transformations,
            }
        }

    except Exception as e:
        logger.error(f"Failed to get response config: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/execute/config/{connector_type}")
async def delete_response_config(
    connector_type: str,
    action_name: Optional[str] = None,
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Delete response configuration.
    """
    try:
        success = ResponseTransformationService.delete_config(
            db, str(current_user.id), connector_type, action_name
        )

        if success:
            return {"success": True, "message": "Configuration deleted"}
        else:
            return {"success": False, "message": "Configuration not found"}

    except Exception as e:
        logger.error(f"Failed to delete response config: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ACTION STRING EXECUTION ====================
# NOTE: This must be defined AFTER specific routes like /execute/config
# to avoid conflicts

@router.post("/execute/{action_string}", response_model=ExecuteResponse)
async def execute_action_string(
    action_string: str = Path(..., description="Action string in format 'connector.action'"),
    parameters: Dict[str, Any] = Body(default={}),
    current_user: User = Depends(verify_api_key_dependency),
    db: Session = Depends(get_db)
):
    """
    Execute an action using dot notation string.

    Method 3: String-based execution (e.g., "gmail.send_email")
    """
    # Parse action string
    parts = action_string.split('.')
    if len(parts) != 2:
        raise HTTPException(
            status_code=400,
            detail="Invalid action string format. Use 'connector.action' (e.g., 'gmail.send_email')"
        )

    connector_type, action_name = parts

    result = await execute_action_internal(
        current_user,
        connector_type,
        action_name,
        parameters,
        db
    )

    return ExecuteResponse(**result)
