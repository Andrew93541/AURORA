"""
Metrics Collector
Collects and aggregates evaluation metrics
"""
from typing import Dict, Any, List
from datetime import datetime, timedelta
from collections import defaultdict
from loguru import logger


class MetricsCollector:
    """
    Collects and analyzes performance metrics
    """
    
    def __init__(self):
        """Initialize metrics collector"""
        self.metrics: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        logger.info("Metrics collector initialized")
    
    def record_task_metrics(
        self,
        task_id: str,
        success: bool,
        execution_time: float,
        steps_completed: int,
        errors_count: int = 0
    ):
        """Record metrics for a completed task"""
        metric = {
            "task_id": task_id,
            "timestamp": datetime.now().isoformat(),
            "success": success,
            "execution_time": execution_time,
            "steps_completed": steps_completed,
            "errors_count": errors_count,
            "success_rate": 1.0 if success else 0.0
        }
        
        self.metrics["tasks"].append(metric)
        logger.debug(f"Recorded task metrics: {task_id}")
    
    def get_success_rate(self, days: int = 7) -> float:
        """Calculate success rate over period"""
        cutoff = datetime.now() - timedelta(days=days)
        
        recent_tasks = [
            m for m in self.metrics["tasks"]
            if datetime.fromisoformat(m["timestamp"]) > cutoff
        ]
        
        if not recent_tasks:
            return 0.0
        
        successful = sum(1 for t in recent_tasks if t["success"])
        return successful / len(recent_tasks)
    
    def get_average_execution_time(self, days: int = 7) -> float:
        """Calculate average execution time"""
        cutoff = datetime.now() - timedelta(days=days)
        
        recent_tasks = [
            m for m in self.metrics["tasks"]
            if datetime.fromisoformat(m["timestamp"]) > cutoff
        ]
        
        if not recent_tasks:
            return 0.0
        
        total_time = sum(t["execution_time"] for t in recent_tasks)
        return total_time / len(recent_tasks)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        return {
            "total_tasks": len(self.metrics["tasks"]),
            "success_rate_7d": self.get_success_rate(7),
            "success_rate_30d": self.get_success_rate(30),
            "avg_execution_time_7d": self.get_average_execution_time(7),
            "avg_execution_time_30d": self.get_average_execution_time(30)
        }


# Global instance
metrics_collector = MetricsCollector()
