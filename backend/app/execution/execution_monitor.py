"""
Execution Monitor
Real-time execution tracking and progress monitoring
"""
from typing import Dict, Any, Optional, Callable
from datetime import datetime
import asyncio
from loguru import logger


class ExecutionMonitor:
    """
    Monitors task execution in real-time
    Tracks progress, performance, and resource usage
    """
    
    def __init__(self):
        """Initialize execution monitor"""
        self.active_executions: Dict[str, Dict[str, Any]] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self.progress_callbacks: Dict[str, List[Callable]] = {}
        
        logger.info("Execution monitor initialized")
    
    def start_monitoring(self, task_id: str, total_steps: int = 1) -> str:
        """
        Start monitoring a task execution
        
        Args:
            task_id: Task identifier
            total_steps: Total number of steps
            
        Returns:
            Execution ID
        """
        execution_id = f"{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.active_executions[execution_id] = {
            "task_id": task_id,
            "execution_id": execution_id,
            "status": "running",
            "start_time": datetime.now().isoformat(),
            "end_time": None,
            "total_steps": total_steps,
            "completed_steps": 0,
            "current_step": None,
            "progress_percent": 0.0,
            "errors": [],
            "warnings": [],
            "metrics": {
                "operations_count": 0,
                "files_processed": 0,
                "bytes_processed": 0
            }
        }
        
        logger.info(f"Started monitoring execution: {execution_id}")
        return execution_id
    
    def update_progress(
        self,
        execution_id: str,
        step_number: int,
        step_description: str,
        progress_percent: Optional[float] = None
    ):
        """Update execution progress"""
        if execution_id not in self.active_executions:
            logger.warning(f"Execution not found: {execution_id}")
            return
        
        execution = self.active_executions[execution_id]
        execution["completed_steps"] = step_number
        execution["current_step"] = step_description
        
        if progress_percent is not None:
            execution["progress_percent"] = progress_percent
        else:
            execution["progress_percent"] = (
                step_number / execution["total_steps"] * 100
            )
        
        logger.debug(f"Progress update: {execution_id} - {execution['progress_percent']:.1f}%")
        
        # Trigger callbacks
        self._trigger_callbacks(execution_id, execution)
    
    def log_operation(
        self,
        execution_id: str,
        operation_type: str,
        details: Dict[str, Any]
    ):
        """Log an operation during execution"""
        if execution_id not in self.active_executions:
            return
        
        execution = self.active_executions[execution_id]
        execution["metrics"]["operations_count"] += 1
        
        if "files_processed" in details:
            execution["metrics"]["files_processed"] += details["files_processed"]
        
        if "bytes_processed" in details:
            execution["metrics"]["bytes_processed"] += details["bytes_processed"]
    
    def log_error(self, execution_id: str, error: str):
        """Log an error during execution"""
        if execution_id not in self.active_executions:
            return
        
        self.active_executions[execution_id]["errors"].append({
            "timestamp": datetime.now().isoformat(),
            "error": error
        })
        
        logger.error(f"Execution error [{execution_id}]: {error}")
    
    def log_warning(self, execution_id: str, warning: str):
        """Log a warning during execution"""
        if execution_id not in self.active_executions:
            return
        
        self.active_executions[execution_id]["warnings"].append({
            "timestamp": datetime.now().isoformat(),
            "warning": warning
        })
        
        logger.warning(f"Execution warning [{execution_id}]: {warning}")
    
    def complete_execution(
        self,
        execution_id: str,
        status: str = "completed",
        result: Optional[Dict[str, Any]] = None
    ):
        """Mark execution as complete"""
        if execution_id not in self.active_executions:
            return
        
        execution = self.active_executions[execution_id]
        execution["status"] = status
        execution["end_time"] = datetime.now().isoformat()
        execution["result"] = result
        
        # Calculate duration
        start = datetime.fromisoformat(execution["start_time"])
        end = datetime.fromisoformat(execution["end_time"])
        execution["duration_seconds"] = (end - start).total_seconds()
        
        # Move to history
        self.execution_history.append(execution.copy())
        del self.active_executions[execution_id]
        
        logger.info(f"Execution completed: {execution_id} - {status}")
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get current execution status"""
        if execution_id in self.active_executions:
            return self.active_executions[execution_id].copy()
        
        # Check history
        for execution in self.execution_history:
            if execution["execution_id"] == execution_id:
                return execution.copy()
        
        return None
    
    def get_active_executions(self) -> List[Dict[str, Any]]:
        """Get all active executions"""
        return list(self.active_executions.values())
    
    def register_callback(self, execution_id: str, callback: Callable):
        """Register a progress callback"""
        if execution_id not in self.progress_callbacks:
            self.progress_callbacks[execution_id] = []
        
        self.progress_callbacks[execution_id].append(callback)
    
    def _trigger_callbacks(self, execution_id: str, execution_data: Dict[str, Any]):
        """Trigger progress callbacks"""
        if execution_id in self.progress_callbacks:
            for callback in self.progress_callbacks[execution_id]:
                try:
                    callback(execution_data)
                except Exception as e:
                    logger.error(f"Callback error: {e}")


# Global instance
execution_monitor = ExecutionMonitor()
