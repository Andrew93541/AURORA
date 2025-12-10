"""
System Information API Routes
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Dict, Any
import psutil
from datetime import datetime

from app.db.database import db
from app.core.config import settings
from loguru import logger


router = APIRouter(prefix="/system", tags=["system"])


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    database_connected: bool
    agents_enabled: Dict[str, bool]


class MetricsResponse(BaseModel):
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float
    uptime_seconds: float


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check"""
    try:
        # Check database connection
        db_connected = await db.health_check()
        
        # Check agent configuration
        agents_enabled = {
            "perception": settings.agent_perception_enabled,
            "planner": settings.agent_planner_enabled,
            "executor": settings.agent_executor_enabled,
            "evaluator": settings.agent_evaluator_enabled,
            "trainer": settings.agent_trainer_enabled
        }
        
        return HealthResponse(
            status="healthy" if db_connected else "degraded",
            timestamp=datetime.utcnow(),
            database_connected=db_connected,
            agents_enabled=agents_enabled
        )
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get system performance metrics"""
    try:
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory metrics
        memory = psutil.virtual_memory()
        memory_used_gb = memory.used / (1024 ** 3)
        memory_total_gb = memory.total / (1024 ** 3)
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_used_gb = disk.used / (1024 ** 3)
        disk_total_gb = disk.total / (1024 ** 3)
        
        # Uptime
        boot_time = psutil.boot_time()
        uptime_seconds = datetime.now().timestamp() - boot_time
        
        return MetricsResponse(
            cpu_percent=cpu_percent,
            memory_percent=memory.percent,
            memory_used_gb=round(memory_used_gb, 2),
            memory_total_gb=round(memory_total_gb, 2),
            disk_percent=disk.percent,
            disk_used_gb=round(disk_used_gb, 2),
            disk_total_gb=round(disk_total_gb, 2),
            uptime_seconds=uptime_seconds
        )
        
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/config")
async def get_config():
    """Get system configuration (non-sensitive)"""
    return {
        "mongodb_db_name": settings.mongodb_db_name,
        "api_port": settings.api_port,
        "log_level": settings.log_level,
        "sandbox_enabled": settings.sandbox_enabled,
        "sandbox_dry_run": settings.sandbox_dry_run,
        "agents_enabled": {
            "perception": settings.agent_perception_enabled,
            "planner": settings.agent_planner_enabled,
            "executor": settings.agent_executor_enabled,
            "evaluator": settings.agent_evaluator_enabled,
            "trainer": settings.agent_trainer_enabled
        }
    }
