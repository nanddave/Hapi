"""
API logs endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from loguru import logger

from src.config.database import get_db
from src.models.user import User
from src.models.log import APILog
from src.middleware.auth import verify_api_key_dependency, verify_jwt_token


router = APIRouter()


# ==================== SCHEMAS ====================

class APILogResponse(BaseModel):
    """API log response."""
    id: str
    connector_type: str
    action_name: str
    status_code: int
    execution_time_ms: int
    created_at: str
    request_params: Optional[dict]
    response_data: Optional[dict]
    error_code: Optional[str]


class APILogsListResponse(BaseModel):
    """List of API logs."""
    success: bool
    count: int
    total: int
    page: int
    page_size: int
    logs: List[APILogResponse]


class APIStatsResponse(BaseModel):
    """API statistics response."""
    success: bool
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_execution_time_ms: float
    requests_by_connector: dict
    requests_by_action: dict


# ==================== LOG ENDPOINTS ====================

@router.get("/logs", response_model=APILogsListResponse)
async def list_logs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    connector_type: Optional[str] = Query(None, description="Filter by connector type"),
    action_name: Optional[str] = Query(None, description="Filter by action name"),
    status_code: Optional[int] = Query(None, description="Filter by status code"),
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    List API logs for the current user.
    """
    try:
        # Build query
        query = db.query(APILog).filter(APILog.user_id == current_user.id)

        # Apply filters
        if connector_type:
            query = query.filter(APILog.connector_type == connector_type)

        if action_name:
            query = query.filter(APILog.action_name == action_name)

        if status_code:
            query = query.filter(APILog.status_code == status_code)

        # Get total count
        total = query.count()

        # Apply pagination
        offset = (page - 1) * page_size
        logs = query.order_by(APILog.created_at.desc()).offset(offset).limit(page_size).all()

        # Convert to response
        log_list = [
            APILogResponse(
                id=str(log.id),
                connector_type=log.connector_type,
                action_name=log.action_name,
                status_code=log.status_code,
                execution_time_ms=log.execution_time_ms,
                created_at=log.created_at.isoformat(),
                request_params=log.request_params,
                response_data=log.response_data,
                error_code=log.error_code
            )
            for log in logs
        ]

        return APILogsListResponse(
            success=True,
            count=len(log_list),
            total=total,
            page=page,
            page_size=page_size,
            logs=log_list
        )

    except Exception as e:
        logger.error(f"Failed to list logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs/{log_id}", response_model=APILogResponse)
async def get_log(
    log_id: str,
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    Get a specific API log.
    """
    try:
        import uuid
        log_uuid = uuid.UUID(log_id)

        log = db.query(APILog).filter(
            APILog.id == log_uuid,
            APILog.user_id == current_user.id
        ).first()

        if not log:
            raise HTTPException(status_code=404, detail="Log not found")

        return APILogResponse(
            id=str(log.id),
            connector_type=log.connector_type,
            action_name=log.action_name,
            status_code=log.status_code,
            execution_time_ms=log.execution_time_ms,
            created_at=log.created_at.isoformat(),
            request_params=log.request_params,
            response_data=log.response_data,
            error_code=log.error_code
        )

    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid log ID format")
    except Exception as e:
        logger.error(f"Failed to get log: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/logs/{log_id}")
async def delete_log(
    log_id: str,
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    Delete a specific API log.
    """
    try:
        import uuid
        log_uuid = uuid.UUID(log_id)

        log = db.query(APILog).filter(
            APILog.id == log_uuid,
            APILog.user_id == current_user.id
        ).first()

        if not log:
            raise HTTPException(status_code=404, detail="Log not found")

        db.delete(log)
        db.commit()

        return {"success": True, "message": "Log deleted successfully"}

    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid log ID format")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete log: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/logs")
async def delete_all_logs(
    connector_type: Optional[str] = Query(None, description="Delete logs for specific connector"),
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    Delete all logs for the current user (optionally filtered by connector).
    """
    try:
        # Build query
        query = db.query(APILog).filter(APILog.user_id == current_user.id)

        if connector_type:
            query = query.filter(APILog.connector_type == connector_type)

        # Count before delete
        count = query.count()

        # Delete
        query.delete()
        db.commit()

        return {
            "success": True,
            "message": f"Deleted {count} logs",
            "deleted_count": count
        }

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs/stats", response_model=APIStatsResponse)
async def get_stats(
    connector_type: Optional[str] = Query(None, description="Filter by connector type"),
    current_user: User = Depends(verify_jwt_token),
    db: Session = Depends(get_db)
):
    """
    Get API usage statistics for the current user.
    """
    try:
        from sqlalchemy import func

        # Build base query
        query = db.query(APILog).filter(APILog.user_id == current_user.id)

        if connector_type:
            query = query.filter(APILog.connector_type == connector_type)

        # Total requests
        total_requests = query.count()

        # Successful vs failed
        successful_requests = query.filter(APILog.status_code == 200).count()
        failed_requests = total_requests - successful_requests

        # Average execution time
        avg_time_result = query.with_entities(
            func.avg(APILog.execution_time_ms)
        ).scalar()
        avg_execution_time = float(avg_time_result) if avg_time_result else 0.0

        # Requests by connector
        connector_stats = db.query(
            APILog.connector_type,
            func.count(APILog.id).label('count')
        ).filter(
            APILog.user_id == current_user.id
        ).group_by(
            APILog.connector_type
        ).all()

        requests_by_connector = {stat[0]: stat[1] for stat in connector_stats}

        # Requests by action
        action_stats = db.query(
            APILog.action_name,
            func.count(APILog.id).label('count')
        ).filter(
            APILog.user_id == current_user.id
        ).group_by(
            APILog.action_name
        ).all()

        requests_by_action = {stat[0]: stat[1] for stat in action_stats}

        return APIStatsResponse(
            success=True,
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_execution_time_ms=round(avg_execution_time, 2),
            requests_by_connector=requests_by_connector,
            requests_by_action=requests_by_action
        )

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
