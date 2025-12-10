"""
Pattern Learner
Learns from successful and failed patterns
"""
from typing import Dict, Any, List
from collections import defaultdict
from loguru import logger


class PatternLearner:
    """
    Learns patterns from task execution history
    """
    
    def __init__(self):
        """Initialize pattern learner"""
        self.patterns: Dict[str, Dict[str, Any]] = {}
        self.success_patterns: List[Dict[str, Any]] = []
        self.failure_patterns: List[Dict[str, Any]] = []
        logger.info("Pattern learner initialized")
    
    def learn_from_task(
        self,
        task_type: str,
        parameters: Dict[str, Any],
        success: bool,
        execution_time: float
    ):
        """Learn from a completed task"""
        pattern_key = f"{task_type}:{str(sorted(parameters.items()))}"
        
        if pattern_key not in self.patterns:
            self.patterns[pattern_key] = {
                "task_type": task_type,
                "parameters": parameters,
                "executions": 0,
                "successes": 0,
                "failures": 0,
                "avg_time": 0.0
            }
        
        pattern = self.patterns[pattern_key]
        pattern["executions"] += 1
        
        if success:
            pattern["successes"] += 1
            self.success_patterns.append({
                "task_type": task_type,
                "parameters": parameters,
                "execution_time": execution_time
            })
        else:
            pattern["failures"] += 1
            self.failure_patterns.append({
                "task_type": task_type,
                "parameters": parameters
            })
        
        # Update average time
        pattern["avg_time"] = (
            (pattern["avg_time"] * (pattern["executions"] - 1) + execution_time)
            / pattern["executions"]
        )
        
        logger.debug(f"Learned from task: {task_type}")
    
    def get_best_patterns(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most successful patterns"""
        sorted_patterns = sorted(
            self.patterns.values(),
            key=lambda x: x["successes"] / max(x["executions"], 1),
            reverse=True
        )
        return sorted_patterns[:limit]
    
    def get_improvement_suggestions(self) -> List[str]:
        """Get suggestions for improvement"""
        suggestions = []
        
        for pattern in self.patterns.values():
            if pattern["executions"] >= 5:
                success_rate = pattern["successes"] / pattern["executions"]
                
                if success_rate < 0.5:
                    suggestions.append(
                        f"Low success rate for {pattern['task_type']}: {success_rate:.1%}"
                    )
                
                if pattern["avg_time"] > 30:
                    suggestions.append(
                        f"Slow execution for {pattern['task_type']}: {pattern['avg_time']:.1f}s"
                    )
        
        return suggestions


# Global instance
pattern_learner = PatternLearner()
