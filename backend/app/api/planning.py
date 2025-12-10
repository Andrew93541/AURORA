"""
Planning API Routes
Advanced planning management endpoints
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from app.planning.script_generator import script_generator
from app.planning.dependency_graph import DependencyGraph
from app.planning.resource_estimator import resource_estimator
from app.planning.optimizer import execution_optimizer
from loguru import logger


router = APIRouter(prefix="/planning", tags=["planning"])


class ScriptGenerationRequest(BaseModel):
    task_type: str
    parameters: Dict[str, Any]
    language: str = "python"  # python, powershell, bash


class ResourceEstimateRequest(BaseModel):
    task_type: str
    parameters: Dict[str, Any]


class OptimizationRequest(BaseModel):
    tasks: List[Dict[str, Any]]


@router.post("/generate-script")
async def generate_script(request: ScriptGenerationRequest):
    """
    Generate executable script for task
    """
    try:
        if request.language == "python":
            script = script_generator.generate_python_script(
                request.task_type,
                request.parameters
            )
        elif request.language == "powershell":
            script = script_generator.generate_powershell_script(
                request.task_type,
                request.parameters
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported language: {request.language}"
            )
        
        # Validate script
        is_valid = script_generator.validate_script(script, request.language)
        
        return {
            "success": True,
            "script": script,
            "language": request.language,
            "valid": is_valid,
            "task_type": request.task_type
        }
        
    except Exception as e:
        logger.error(f"Script generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/estimate")
async def estimate_resources(request: ResourceEstimateRequest):
    """
    Estimate resource requirements for task
    """
    try:
        estimate = resource_estimator.get_full_estimate(
            request.task_type,
            request.parameters
        )
        
        return {
            "success": True,
            "estimate": estimate
        }
        
    except Exception as e:
        logger.error(f"Resource estimation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/optimize")
async def optimize_execution(request: OptimizationRequest):
    """
    Optimize execution plan
    """
    try:
        optimized_tasks = execution_optimizer.optimize_plan(request.tasks)
        
        savings = execution_optimizer.estimate_savings(
            request.tasks,
            optimized_tasks
        )
        
        suggestions = execution_optimizer.suggest_improvements(request.tasks)
        
        return {
            "success": True,
            "original_task_count": len(request.tasks),
            "optimized_task_count": len(optimized_tasks),
            "optimized_tasks": optimized_tasks,
            "savings": savings,
            "suggestions": suggestions
        }
        
    except Exception as e:
        logger.error(f"Optimization error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/dependencies")
async def build_dependency_graph(tasks: List[Dict[str, Any]]):
    """
    Build dependency graph for tasks
    """
    try:
        graph = DependencyGraph()
        
        # Add all tasks
        for i, task in enumerate(tasks):
            task_id = f"task_{i+1}"
            graph.add_task(task_id, task)
            
            # Add sequential dependencies by default
            if i > 0:
                graph.add_dependency(task_id, f"task_{i}")
        
        # Check for cycles
        cycle = graph.detect_circular_dependencies()
        if cycle:
            return {
                "success": False,
                "error": "Circular dependency detected",
                "cycle": cycle
            }
        
        # Get execution order
        execution_order = graph.topological_sort()
        parallel_groups = graph.get_parallel_groups()
        critical_path, total_time = graph.get_critical_path()
        
        return {
            "success": True,
            "task_count": len(tasks),
            "execution_order": execution_order,
            "parallel_groups": parallel_groups,
            "critical_path": critical_path,
            "estimated_total_time": total_time,
            "visualization": graph.visualize()
        }
        
    except Exception as e:
        logger.error(f"Dependency graph error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/cache/stats")
async def get_cache_stats():
    """Get optimizer cache statistics"""
    try:
        cache_size = len(execution_optimizer.cache)
        
        return {
            "success": True,
            "cache_size": cache_size,
            "cache_keys": list(execution_optimizer.cache.keys())
        }
        
    except Exception as e:
        logger.error(f"Cache stats error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/cache")
async def clear_cache():
    """Clear optimizer cache"""
    try:
        execution_optimizer.clear_cache()
        
        return {
            "success": True,
            "message": "Cache cleared"
        }
        
    except Exception as e:
        logger.error(f"Cache clear error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
