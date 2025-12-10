"""
AURORA Evaluator Agent
Judges task success/failure and calculates rewards
"""
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.db.models import AgentType
from loguru import logger


class EvaluatorAgent(BaseAgent):
    """
    Evaluator Agent - Judgment and scoring layer
    Responsibilities:
    - Success/failure detection
    - Reward calculation
    - Metric collection
    - Quality assessment
    """
    
    def __init__(self):
        super().__init__(AgentType.EVALUATOR, "Evaluator Agent")
    
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate task execution results
        
        Args:
            input_data: {
                "task_result": {...},
                "expected_outcome": {...},
                "steps_completed": int,
                "total_steps": int
            }
            task_id: Optional task ID
            
        Returns:
            {
                "success": bool,
                "reward": float (0.0-1.0),
                "metrics": {...},
                "feedback": str
            }
        """
        task_result = input_data.get("task_result", {})
        steps_completed = input_data.get("steps_completed", 0)
        total_steps = input_data.get("total_steps", 1)
        
        # Calculate completion rate
        completion_rate = steps_completed / total_steps if total_steps > 0 else 0.0
        
        # Determine success
        success = task_result.get("success", False) and completion_rate >= 0.8
        
        # Calculate reward score
        reward = self._calculate_reward(
            success=success,
            completion_rate=completion_rate,
            task_result=task_result
        )
        
        # Collect metrics
        metrics = self._collect_metrics(input_data)
        
        # Generate feedback
        feedback = self._generate_feedback(success, completion_rate, metrics)
        
        logger.info(f"Evaluation: success={success}, reward={reward:.2f}, completion={completion_rate:.2%}")
        
        return {
            "success": success,
            "reward": reward,
            "metrics": metrics,
            "feedback": feedback,
            "completion_rate": completion_rate
        }
    
    def _calculate_reward(
        self,
        success: bool,
        completion_rate: float,
        task_result: Dict[str, Any]
    ) -> float:
        """
        Calculate reward score (0.0 to 1.0)
        
        Reward factors:
        - Task success: 0.5
        - Completion rate: 0.3
        - Efficiency: 0.2
        """
        reward = 0.0
        
        # Success component (50%)
        if success:
            reward += 0.5
        
        # Completion rate component (30%)
        reward += completion_rate * 0.3
        
        # Efficiency component (20%)
        # Based on whether it was done in dry-run or actual execution
        if not task_result.get("dry_run", True):
            reward += 0.2
        else:
            reward += 0.1  # Partial credit for dry-run
        
        return min(reward, 1.0)
    
    def _collect_metrics(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Collect performance metrics"""
        task_result = input_data.get("task_result", {})
        
        metrics = {
            "steps_completed": input_data.get("steps_completed", 0),
            "total_steps": input_data.get("total_steps", 0),
            "actions_taken": len(task_result.get("actions_taken", [])),
            "dry_run": task_result.get("dry_run", True),
            "errors": 1 if task_result.get("error") else 0
        }
        
        return metrics
    
    def _generate_feedback(
        self,
        success: bool,
        completion_rate: float,
        metrics: Dict[str, Any]
    ) -> str:
        """Generate human-readable feedback"""
        if success:
            if completion_rate == 1.0:
                return "Task completed successfully with all steps executed."
            else:
                return f"Task completed successfully ({completion_rate:.0%} of steps executed)."
        else:
            if metrics.get("errors", 0) > 0:
                return "Task failed due to execution errors."
            elif completion_rate < 0.5:
                return "Task incomplete - less than half of steps were executed."
            else:
                return "Task partially completed but did not meet success criteria."


# Global instance
evaluator_agent = EvaluatorAgent()
