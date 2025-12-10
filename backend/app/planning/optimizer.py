"""
Execution Optimizer
Optimizes task execution plans for efficiency
"""
from typing import Dict, List, Any, Tuple
from collections import defaultdict
from loguru import logger


class ExecutionOptimizer:
    """
    Optimize task execution plans
    - Batch similar operations
    - Minimize I/O operations
    - Cache results
    - Optimize execution order
    """
    
    def __init__(self):
        """Initialize optimizer"""
        self.cache: Dict[str, Any] = {}
        self.batch_threshold = 3  # Minimum tasks to batch
        logger.info("Execution optimizer initialized")
    
    def optimize_plan(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Optimize execution plan
        
        Args:
            tasks: List of tasks to optimize
            
        Returns:
            Optimized task list
        """
        if len(tasks) <= 1:
            return tasks
        
        logger.info(f"Optimizing plan with {len(tasks)} tasks")
        
        # Step 1: Group similar tasks
        batched = self._batch_similar_tasks(tasks)
        
        # Step 2: Optimize I/O operations
        optimized = self._optimize_io(batched)
        
        # Step 3: Reorder for cache efficiency
        reordered = self._optimize_cache_usage(optimized)
        
        logger.info(f"Optimization complete: {len(tasks)} -> {len(reordered)} tasks")
        return reordered
    
    def _batch_similar_tasks(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Batch similar tasks together
        
        Args:
            tasks: List of tasks
            
        Returns:
            List with batched tasks
        """
        # Group by task type and location
        groups = defaultdict(list)
        
        for task in tasks:
            task_type = task.get("type", "unknown")
            location = task.get("parameters", {}).get("location", "")
            
            key = f"{task_type}:{location}"
            groups[key].append(task)
        
        result = []
        
        for key, group in groups.items():
            if len(group) >= self.batch_threshold:
                # Create batch task
                batch_task = {
                    "type": "batch",
                    "original_type": group[0]["type"],
                    "tasks": group,
                    "count": len(group),
                    "parameters": group[0].get("parameters", {})
                }
                result.append(batch_task)
                logger.debug(f"Batched {len(group)} {key} tasks")
            else:
                # Keep individual tasks
                result.extend(group)
        
        return result
    
    def _optimize_io(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Optimize I/O operations
        
        Args:
            tasks: List of tasks
            
        Returns:
            I/O optimized task list
        """
        # Separate read and write operations
        reads = []
        writes = []
        others = []
        
        for task in tasks:
            task_type = task.get("type", "")
            
            if task_type in ["find_files", "system_info"]:
                reads.append(task)
            elif task_type in ["organize_files", "delete_files", "backup_files"]:
                writes.append(task)
            else:
                others.append(task)
        
        # Optimize order: reads first, then writes
        # This allows caching of read results
        optimized = reads + others + writes
        
        if len(reads) > 0 and len(writes) > 0:
            logger.debug(f"I/O optimization: {len(reads)} reads before {len(writes)} writes")
        
        return optimized
    
    def _optimize_cache_usage(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Reorder tasks to maximize cache hits
        
        Args:
            tasks: List of tasks
            
        Returns:
            Cache-optimized task list
        """
        # Group tasks that access same locations
        location_groups = defaultdict(list)
        no_location = []
        
        for task in tasks:
            location = task.get("parameters", {}).get("location")
            
            if location:
                location_groups[location].append(task)
            else:
                no_location.append(task)
        
        # Reorder: process all tasks for same location together
        result = []
        for location, group in location_groups.items():
            result.extend(group)
            logger.debug(f"Grouped {len(group)} tasks for location: {location}")
        
        result.extend(no_location)
        
        return result
    
    def estimate_savings(
        self,
        original_tasks: List[Dict[str, Any]],
        optimized_tasks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Estimate time/resource savings from optimization
        
        Args:
            original_tasks: Original task list
            optimized_tasks: Optimized task list
            
        Returns:
            Savings estimate
        """
        savings = {
            "task_reduction": len(original_tasks) - len(optimized_tasks),
            "task_reduction_percent": 0.0,
            "estimated_time_saved_seconds": 0.0,
            "estimated_time_saved_percent": 0.0,
        }
        
        if len(original_tasks) > 0:
            savings["task_reduction_percent"] = (
                savings["task_reduction"] / len(original_tasks) * 100
            )
        
        # Estimate time savings from batching
        # Batched tasks save ~30% overhead per task
        batched_count = sum(
            1 for task in optimized_tasks 
            if task.get("type") == "batch"
        )
        
        if batched_count > 0:
            # Assume 2 seconds overhead per task
            overhead_saved = batched_count * 2 * 0.3
            savings["estimated_time_saved_seconds"] = overhead_saved
        
        # Estimate time savings from I/O optimization
        # Better I/O order saves ~10% on file operations
        file_ops = sum(
            1 for task in original_tasks
            if task.get("type") in ["organize_files", "find_files", "backup_files"]
        )
        
        if file_ops > 0:
            io_savings = file_ops * 5 * 0.1  # 5 seconds per op, 10% savings
            savings["estimated_time_saved_seconds"] += io_savings
        
        logger.info(f"Optimization savings: {savings['task_reduction']} tasks, "
                   f"{savings['estimated_time_saved_seconds']:.1f}s")
        
        return savings
    
    def cache_result(self, key: str, value: Any):
        """
        Cache a result for reuse
        
        Args:
            key: Cache key
            value: Value to cache
        """
        self.cache[key] = value
        logger.debug(f"Cached result for: {key}")
    
    def get_cached(self, key: str) -> Any:
        """
        Get cached result
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        value = self.cache.get(key)
        if value:
            logger.debug(f"Cache hit for: {key}")
        return value
    
    def clear_cache(self):
        """Clear all cached results"""
        count = len(self.cache)
        self.cache.clear()
        logger.info(f"Cleared {count} cached results")
    
    def suggest_improvements(
        self,
        tasks: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Suggest improvements to task plan
        
        Args:
            tasks: List of tasks
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Check for duplicate tasks
        task_signatures = {}
        for task in tasks:
            sig = f"{task.get('type')}:{task.get('parameters')}"
            if sig in task_signatures:
                suggestions.append(
                    f"Duplicate task detected: {task.get('type')}"
                )
            task_signatures[sig] = task
        
        # Check for inefficient ordering
        task_types = [t.get("type") for t in tasks]
        if "backup_files" in task_types and "delete_files" in task_types:
            backup_idx = task_types.index("backup_files")
            delete_idx = task_types.index("delete_files")
            
            if delete_idx < backup_idx:
                suggestions.append(
                    "Consider backing up before deleting files"
                )
        
        # Check for resource-intensive tasks
        intensive_count = sum(
            1 for task in tasks
            if task.get("type") in ["backup_files", "organize_files"]
        )
        
        if intensive_count > 5:
            suggestions.append(
                f"Plan has {intensive_count} resource-intensive tasks. "
                "Consider splitting into multiple sessions."
            )
        
        return suggestions


# Global instance
execution_optimizer = ExecutionOptimizer()
