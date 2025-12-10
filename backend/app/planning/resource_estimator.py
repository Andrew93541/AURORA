"""
Resource Estimator
Estimates time, memory, and disk requirements for tasks
"""
from typing import Dict, Any, Optional
from datetime import timedelta
from loguru import logger
import psutil


class ResourceEstimator:
    """
    Estimate resource requirements for tasks
    Uses historical data and heuristics
    """
    
    def __init__(self):
        """Initialize resource estimator"""
        self.history: Dict[str, list] = {}
        
        # Base estimates (in seconds) for different task types
        self.base_estimates = {
            "organize_files": 5.0,
            "find_files": 3.0,
            "delete_files": 2.0,
            "backup_files": 30.0,
            "open_app": 1.0,
            "system_info": 0.5,
            "schedule_task": 0.5,
        }
        
        # Complexity multipliers
        self.complexity_factors = {
            "simple": 1.0,
            "moderate": 2.0,
            "complex": 4.0,
            "very_complex": 8.0,
        }
        
        logger.info("Resource estimator initialized")
    
    def estimate_time(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> float:
        """
        Estimate execution time in seconds
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Estimated time in seconds
        """
        # Get base estimate
        base_time = self.base_estimates.get(task_type, 5.0)
        
        # Adjust based on parameters
        multiplier = 1.0
        
        if task_type == "organize_files":
            # Estimate based on file count
            location = parameters.get("location", "downloads")
            file_count = self._estimate_file_count(location)
            multiplier = max(1.0, file_count / 100)
        
        elif task_type == "find_files":
            # Search is slower for larger directories
            multiplier = 2.0
        
        elif task_type == "backup_files":
            # Backup time depends on data size
            source = parameters.get("source", "documents")
            size_gb = self._estimate_directory_size(source)
            multiplier = max(1.0, size_gb / 10)  # 10GB per base unit
        
        estimated_time = base_time * multiplier
        
        # Add buffer (20%)
        estimated_time *= 1.2
        
        logger.debug(f"Time estimate for {task_type}: {estimated_time:.1f}s")
        return estimated_time
    
    def estimate_memory(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> float:
        """
        Estimate memory requirements in MB
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Estimated memory in MB
        """
        # Base memory requirements
        base_memory = {
            "organize_files": 50,
            "find_files": 30,
            "delete_files": 20,
            "backup_files": 100,
            "open_app": 10,
            "system_info": 5,
            "schedule_task": 5,
        }
        
        memory_mb = base_memory.get(task_type, 50)
        
        # Adjust for file operations
        if task_type in ["organize_files", "backup_files"]:
            location = parameters.get("location", "downloads")
            file_count = self._estimate_file_count(location)
            memory_mb += file_count * 0.1  # 0.1MB per file
        
        logger.debug(f"Memory estimate for {task_type}: {memory_mb:.1f}MB")
        return memory_mb
    
    def estimate_disk(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> float:
        """
        Estimate disk space requirements in GB
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Estimated disk space in GB
        """
        disk_gb = 0.0
        
        if task_type == "backup_files":
            source = parameters.get("source", "documents")
            disk_gb = self._estimate_directory_size(source)
        
        elif task_type == "organize_files":
            # Minimal disk space needed (for temp files)
            disk_gb = 0.1
        
        logger.debug(f"Disk estimate for {task_type}: {disk_gb:.2f}GB")
        return disk_gb
    
    def estimate_cpu_intensity(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> str:
        """
        Estimate CPU intensity
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Intensity level: "low", "medium", "high"
        """
        intensity_map = {
            "organize_files": "medium",
            "find_files": "medium",
            "delete_files": "low",
            "backup_files": "high",
            "open_app": "low",
            "system_info": "low",
            "schedule_task": "low",
        }
        
        intensity = intensity_map.get(task_type, "medium")
        logger.debug(f"CPU intensity for {task_type}: {intensity}")
        return intensity
    
    def assess_risk(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Assess task risks
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Risk assessment dictionary
        """
        risk = {
            "level": "low",
            "factors": [],
            "mitigation": []
        }
        
        # Destructive operations are high risk
        if task_type == "delete_files":
            risk["level"] = "high"
            risk["factors"].append("Destructive operation")
            risk["mitigation"].append("Require user confirmation")
            risk["mitigation"].append("Create backup before deletion")
        
        # Backup operations are medium risk
        elif task_type == "backup_files":
            risk["level"] = "medium"
            risk["factors"].append("Large data transfer")
            risk["mitigation"].append("Verify destination space")
            risk["mitigation"].append("Use incremental backup")
        
        # File organization is low-medium risk
        elif task_type == "organize_files":
            risk["level"] = "medium"
            risk["factors"].append("File movement")
            risk["mitigation"].append("Dry-run mode first")
            risk["mitigation"].append("Log all operations")
        
        logger.debug(f"Risk assessment for {task_type}: {risk['level']}")
        return risk
    
    def get_full_estimate(
        self,
        task_type: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Get complete resource estimate
        
        Args:
            task_type: Type of task
            parameters: Task parameters
            
        Returns:
            Complete estimate dictionary
        """
        estimate = {
            "task_type": task_type,
            "estimated_time_seconds": self.estimate_time(task_type, parameters),
            "estimated_memory_mb": self.estimate_memory(task_type, parameters),
            "estimated_disk_gb": self.estimate_disk(task_type, parameters),
            "cpu_intensity": self.estimate_cpu_intensity(task_type, parameters),
            "risk_assessment": self.assess_risk(task_type, parameters),
            "confidence": self._calculate_confidence(task_type)
        }
        
        # Add human-readable time
        estimate["estimated_time_human"] = str(timedelta(
            seconds=int(estimate["estimated_time_seconds"])
        ))
        
        return estimate
    
    def _estimate_file_count(self, location: str) -> int:
        """Estimate number of files in location"""
        try:
            import os
            from pathlib import Path
            
            home = Path.home()
            target = home / location.capitalize()
            
            if not target.exists():
                return 100  # Default estimate
            
            count = sum(1 for _ in target.iterdir() if _.is_file())
            return max(count, 1)
        
        except Exception:
            return 100  # Default estimate
    
    def _estimate_directory_size(self, location: str) -> float:
        """Estimate directory size in GB"""
        try:
            from pathlib import Path
            
            home = Path.home()
            target = home / location.capitalize()
            
            if not target.exists():
                return 1.0  # Default 1GB
            
            total_size = sum(
                f.stat().st_size for f in target.rglob('*') if f.is_file()
            )
            
            return total_size / (1024 ** 3)  # Convert to GB
        
        except Exception:
            return 1.0  # Default 1GB
    
    def _calculate_confidence(self, task_type: str) -> float:
        """Calculate confidence in estimate (0.0-1.0)"""
        # Higher confidence for tasks we've seen before
        if task_type in self.history and len(self.history[task_type]) > 5:
            return 0.9
        elif task_type in self.base_estimates:
            return 0.7
        else:
            return 0.5
    
    def record_actual(
        self,
        task_type: str,
        actual_time: float,
        actual_memory: float = None,
        actual_disk: float = None
    ):
        """
        Record actual resource usage for learning
        
        Args:
            task_type: Type of task
            actual_time: Actual execution time
            actual_memory: Actual memory used (optional)
            actual_disk: Actual disk used (optional)
        """
        if task_type not in self.history:
            self.history[task_type] = []
        
        self.history[task_type].append({
            "time": actual_time,
            "memory": actual_memory,
            "disk": actual_disk
        })
        
        # Keep only last 100 records
        if len(self.history[task_type]) > 100:
            self.history[task_type] = self.history[task_type][-100:]
        
        logger.debug(f"Recorded actual usage for {task_type}")


# Global instance
resource_estimator = ResourceEstimator()
