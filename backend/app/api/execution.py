"""
Execution API Routes
Execution management and monitoring endpoints
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from app.execution.file_operations import file_operations
from app.execution.rollback_manager import rollback_manager
from app.execution.safety_validator import safety_validator
from app.execution.execution_monitor import execution_monitor
from loguru import logger


router = APIRouter(prefix="/execution", tags=["execution"])


class DryRunToggle(BaseModel):
    enabled: bool


class RollbackRequest(BaseModel):
    restore_point_id: str


@router.post("/toggle-dry-run")
async def toggle_dry_run(request: DryRunToggle):
    """Toggle dry-run mode for file operations"""
    try:
        file_operations.set_dry_run(request.enabled)
        
        return {
            "success": True,
            "dry_run_enabled": request.enabled,
            "message": f"Dry-run mode {'enabled' if request.enabled else 'disabled'}"
        }
    except Exception as e:
        logger.error(f"Toggle dry-run error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/status/{execution_id}")
async def get_execution_status(execution_id: str):
    """Get execution status"""
    try:
        status_data = execution_monitor.get_execution_status(execution_id)
        
        if not status_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Execution not found: {execution_id}"
            )
        
        return {
            "success": True,
            "execution": status_data
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get execution status error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/active")
async def get_active_executions():
    """Get all active executions"""
    try:
        active = execution_monitor.get_active_executions()
        
        return {
            "success": True,
            "count": len(active),
            "executions": active
        }
    except Exception as e:
        logger.error(f"Get active executions error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/rollback")
async def rollback_execution(request: RollbackRequest):
    """Rollback to a restore point"""
    try:
        result = rollback_manager.rollback(request.restore_point_id)
        
        return {
            "success": True,
            "rollback_result": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Rollback error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/restore-points")
async def get_restore_points(task_id: Optional[str] = None):
    """Get restore points"""
    try:
        points = rollback_manager.get_restore_points(task_id)
        
        return {
            "success": True,
            "count": len(points),
            "restore_points": points
        }
    except Exception as e:
        logger.error(f"Get restore points error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/history")
async def get_execution_history(limit: int = 50):
    """Get execution history"""
    try:
        history = execution_monitor.execution_history[-limit:]
        
        return {
            "success": True,
            "count": len(history),
            "history": history
        }
    except Exception as e:
        logger.error(f"Get execution history error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/operations-log")
async def get_operations_log():
    """Get file operations log"""
    try:
        log = file_operations.get_operations_log()
        
        return {
            "success": True,
            "count": len(log),
            "operations": log
        }
    except Exception as e:
        logger.error(f"Get operations log error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
