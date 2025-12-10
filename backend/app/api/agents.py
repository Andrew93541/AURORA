"""
Agent Monitoring API Routes
"""
from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

from app.db.database import db
from app.db.models import AgentType
from loguru import logger


router = APIRouter(prefix="/agents", tags=["agents"])


class AgentStatusResponse(BaseModel):
    agent_type: str
    enabled: bool
    total_executions: int
    successful_executions: int
    average_execution_time_ms: float


class AgentLogResponse(BaseModel):
    id: str
    task_id: str | None
    agent_type: str
    action: str
    timestamp: datetime
    execution_time_ms: float | None
    confidence: float | None
    error: str | None


@router.get("/status", response_model=List[AgentStatusResponse])
async def get_all_agent_status():
    """Get status of all agents"""
    try:
        agent_statuses = []
        
        for agent_type in AgentType:
            # Get agent logs for this type
            pipeline = [
                {"$match": {"agent_type": agent_type.value}},
                {
                    "$group": {
                        "_id": "$agent_type",
                        "total_executions": {"$sum": 1},
                        "successful_executions": {
                            "$sum": {"$cond": [{"$eq": ["$error", None]}, 1, 0]}
                        },
                        "avg_execution_time": {"$avg": "$execution_time_ms"}
                    }
                }
            ]
            
            result = await db.agent_logs.aggregate(pipeline).to_list(length=1)
            
            if result:
                stats = result[0]
                agent_statuses.append(AgentStatusResponse(
                    agent_type=agent_type.value,
                    enabled=True,
                    total_executions=stats.get("total_executions", 0),
                    successful_executions=stats.get("successful_executions", 0),
                    average_execution_time_ms=stats.get("avg_execution_time", 0.0) or 0.0
                ))
            else:
                agent_statuses.append(AgentStatusResponse(
                    agent_type=agent_type.value,
                    enabled=True,
                    total_executions=0,
                    successful_executions=0,
                    average_execution_time_ms=0.0
                ))
        
        return agent_statuses
        
    except Exception as e:
        logger.error(f"Error getting agent status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{agent_name}/logs", response_model=List[AgentLogResponse])
async def get_agent_logs(agent_name: str, limit: int = 50):
    """Get logs for a specific agent"""
    try:
        # Validate agent name
        try:
            agent_type = AgentType(agent_name)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid agent name: {agent_name}"
            )
        
        # Fetch logs
        cursor = db.agent_logs.find(
            {"agent_type": agent_type.value}
        ).sort("timestamp", -1).limit(limit)
        
        logs = []
        async for log_doc in cursor:
            logs.append(AgentLogResponse(
                id=str(log_doc["_id"]),
                task_id=str(log_doc["task_id"]) if log_doc.get("task_id") else None,
                agent_type=log_doc["agent_type"],
                action=log_doc["action"],
                timestamp=log_doc["timestamp"],
                execution_time_ms=log_doc.get("execution_time_ms"),
                confidence=log_doc.get("confidence"),
                error=log_doc.get("error")
            ))
        
        return logs
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
