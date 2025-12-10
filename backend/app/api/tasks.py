"""
Task Management API Routes
"""
from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from bson import ObjectId

from app.db.database import db
from app.db.models import Task, TaskStatus, TaskStep
from app.agents.perception_agent import perception_agent
from app.agents.planner_agent import planner_agent
from app.agents.executor_agent import executor_agent
from app.agents.evaluator_agent import evaluator_agent
from app.agents.trainer_agent import trainer_agent
from app.core.message_bus import message_bus
from loguru import logger


router = APIRouter(prefix="/tasks", tags=["tasks"])


# Request/Response Models
class TaskCreateRequest(BaseModel):
    command: str


class TaskResponse(BaseModel):
    id: str
    command: str
    intent: Optional[str] = None
    status: TaskStatus
    steps: List[dict] = []
    created_at: datetime
    result: Optional[dict] = None


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(request: TaskCreateRequest):
    """
    Create and execute a new task
    
    Flow:
    1. Perception Agent: Classify intent and extract slots
    2. Planner Agent: Generate execution plan
    3. Executor Agent: Execute each step
    4. Evaluator Agent: Evaluate results
    5. Trainer Agent: Learn from execution
    """
    try:
        # Create task in database
        task = Task(
            user_command=request.command,
            status=TaskStatus.PENDING
        )
        
        result = await db.tasks.insert_one(task.model_dump(by_alias=True, exclude={"id"}))
        task_id = str(result.inserted_id)
        
        logger.info(f"Created task {task_id}: {request.command}")
        
        # Publish task created event
        await message_bus.publish(
            topic="task.created",
            sender="api",
            data={"task_id": task_id, "command": request.command},
            correlation_id=task_id
        )
        
        # Update status to processing
        await db.tasks.update_one(
            {"_id": ObjectId(task_id)},
            {
                "$set": {
                    "status": TaskStatus.PROCESSING,
                    "started_at": datetime.utcnow()
                }
            }
        )
        
        # Step 1: Perception Agent
        perception_result = await perception_agent.execute(
            {"command": request.command},
            task_id=task_id
        )
        
        intent = perception_result.get("intent")
        slots = perception_result.get("slots", {})
        
        await db.tasks.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"intent": intent, "slots": slots}}
        )
        
        # Step 2: Planner Agent
        planner_result = await planner_agent.execute(
            {
                "intent": intent,
                "slots": slots,
                "original_command": request.command
            },
            task_id=task_id
        )
        
        steps = planner_result.get("steps", [])
        
        await db.tasks.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"steps": steps}}
        )
        
        # Step 3: Executor Agent (execute each step)
        steps_completed = 0
        execution_results = []
        
        for step in steps:
            # Convert slots to executor parameters
            executor_params = {
                "action": slots.get("action", "query"),
                "parameters": slots
            }
            
            exec_result = await executor_agent.execute(
                executor_params,
                task_id=task_id
            )
            
            execution_results.append(exec_result)
            
            if exec_result.get("success"):
                steps_completed += 1
        
        # Step 4: Evaluator Agent
        evaluator_result = await evaluator_agent.execute(
            {
                "task_result": execution_results[-1] if execution_results else {},
                "steps_completed": steps_completed,
                "total_steps": len(steps)
            },
            task_id=task_id
        )
        
        success = evaluator_result.get("success", False)
        reward = evaluator_result.get("reward", 0.0)
        
        # Step 5: Trainer Agent
        await trainer_agent.execute(
            {
                "task_id": task_id,
                "intent": intent,
                "reward": reward,
                "success": success,
                "metrics": evaluator_result.get("metrics", {})
            },
            task_id=task_id
        )
        
        # Update final task status
        final_status = TaskStatus.COMPLETED if success else TaskStatus.FAILED
        
        await db.tasks.update_one(
            {"_id": ObjectId(task_id)},
            {
                "$set": {
                    "status": final_status,
                    "completed_at": datetime.utcnow(),
                    "result": {
                        "success": success,
                        "reward": reward,
                        "evaluation": evaluator_result,
                        "execution_results": execution_results
                    }
                }
            }
        )
        
        # Publish task completed event
        await message_bus.publish(
            topic="task.completed",
            sender="api",
            data={
                "task_id": task_id,
                "success": success,
                "reward": reward
            },
            correlation_id=task_id
        )
        
        # Fetch and return updated task
        task_doc = await db.tasks.find_one({"_id": ObjectId(task_id)})
        
        return TaskResponse(
            id=task_id,
            command=task_doc["user_command"],
            intent=task_doc.get("intent"),
            status=task_doc["status"],
            steps=[],
            created_at=task_doc["created_at"],
            result=task_doc.get("result")
        )
        
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """Get task by ID"""
    try:
        task_doc = await db.tasks.find_one({"_id": ObjectId(task_id)})
        
        if not task_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found"
            )
        
        return TaskResponse(
            id=task_id,
            command=task_doc["user_command"],
            intent=task_doc.get("intent"),
            status=task_doc["status"],
            steps=task_doc.get("steps", []),
            created_at=task_doc["created_at"],
            result=task_doc.get("result")
        )
        
    except Exception as e:
        logger.error(f"Error fetching task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("", response_model=List[TaskResponse])
async def list_tasks(limit: int = 50, skip: int = 0):
    """List all tasks"""
    try:
        cursor = db.tasks.find().sort("created_at", -1).skip(skip).limit(limit)
        tasks = []
        
        async for task_doc in cursor:
            tasks.append(TaskResponse(
                id=str(task_doc["_id"]),
                command=task_doc["user_command"],
                intent=task_doc.get("intent"),
                status=task_doc["status"],
                steps=task_doc.get("steps", []),
                created_at=task_doc["created_at"],
                result=task_doc.get("result")
            ))
        
        return tasks
        
    except Exception as e:
        logger.error(f"Error listing tasks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{task_id}")
async def cancel_task(task_id: str):
    """Cancel a task"""
    try:
        result = await db.tasks.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"status": TaskStatus.CANCELLED}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found"
            )
        
        return {"message": f"Task {task_id} cancelled"}
        
    except Exception as e:
        logger.error(f"Error cancelling task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
