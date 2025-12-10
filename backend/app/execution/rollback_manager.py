"""
Rollback Manager
Manages operation rollback and restore points
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import json
import shutil
from loguru import logger


class RollbackManager:
    """
    Manages rollback of file operations
    Creates restore points and enables undo functionality
    """
    
    def __init__(self):
        """Initialize rollback manager"""
        self.rollback_dir = Path.home() / ".aurora" / "rollback"
        self.rollback_dir.mkdir(parents=True, exist_ok=True)
        
        self.operations_log: List[Dict[str, Any]] = []
        self.restore_points: Dict[str, Dict[str, Any]] = {}
        
        logger.info(f"Rollback manager initialized: {self.rollback_dir}")
    
    def create_restore_point(self, task_id: str, description: str = "") -> str:
        """
        Create a restore point before operations
        
        Args:
            task_id: Task identifier
            description: Optional description
            
        Returns:
            Restore point ID
        """
        restore_point_id = f"{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        restore_point = {
            "id": restore_point_id,
            "task_id": task_id,
            "description": description,
            "timestamp": datetime.now().isoformat(),
            "operations": []
        }
        
        self.restore_points[restore_point_id] = restore_point
        
        logger.info(f"Created restore point: {restore_point_id}")
        return restore_point_id
    
    def log_operation(
        self,
        restore_point_id: str,
        operation_type: str,
        source: Path,
        destination: Optional[Path] = None,
        backup_path: Optional[Path] = None
    ):
        """
        Log an operation for potential rollback
        
        Args:
            restore_point_id: Restore point ID
            operation_type: Type of operation (move, copy, delete, create)
            source: Source path
            destination: Destination path (for move/copy)
            backup_path: Backup path (if created)
        """
        operation = {
            "type": operation_type,
            "source": str(source),
            "destination": str(destination) if destination else None,
            "backup_path": str(backup_path) if backup_path else None,
            "timestamp": datetime.now().isoformat()
        }
        
        if restore_point_id in self.restore_points:
            self.restore_points[restore_point_id]["operations"].append(operation)
            logger.debug(f"Logged operation: {operation_type} {source}")
    
    def rollback(self, restore_point_id: str) -> Dict[str, Any]:
        """
        Rollback to a restore point
        
        Args:
            restore_point_id: Restore point to rollback to
            
        Returns:
            Rollback result
        """
        if restore_point_id not in self.restore_points:
            raise ValueError(f"Restore point not found: {restore_point_id}")
        
        restore_point = self.restore_points[restore_point_id]
        operations = restore_point["operations"]
        
        result = {
            "restore_point_id": restore_point_id,
            "operations_reversed": 0,
            "operations_failed": 0,
            "errors": []
        }
        
        # Reverse operations in reverse order
        for operation in reversed(operations):
            try:
                self._reverse_operation(operation)
                result["operations_reversed"] += 1
            except Exception as e:
                logger.error(f"Failed to reverse operation: {e}")
                result["operations_failed"] += 1
                result["errors"].append(str(e))
        
        logger.info(f"Rollback complete: {result['operations_reversed']} reversed, "
                   f"{result['operations_failed']} failed")
        
        return result
    
    def _reverse_operation(self, operation: Dict[str, Any]):
        """Reverse a single operation"""
        op_type = operation["type"]
        source = Path(operation["source"])
        destination = Path(operation["destination"]) if operation["destination"] else None
        backup_path = Path(operation["backup_path"]) if operation["backup_path"] else None
        
        if op_type == "move":
            # Reverse move: move back from destination to source
            if destination and destination.exists():
                shutil.move(str(destination), str(source))
                logger.debug(f"Reversed move: {destination} -> {source}")
        
        elif op_type == "copy":
            # Reverse copy: delete the copy
            if destination and destination.exists():
                destination.unlink()
                logger.debug(f"Reversed copy: deleted {destination}")
        
        elif op_type == "delete":
            # Reverse delete: restore from backup
            if backup_path and backup_path.exists():
                shutil.copy2(backup_path, source)
                logger.debug(f"Reversed delete: restored {source}")
        
        elif op_type == "create":
            # Reverse create: delete the created file/dir
            if source.exists():
                if source.is_file():
                    source.unlink()
                else:
                    shutil.rmtree(source)
                logger.debug(f"Reversed create: deleted {source}")
    
    def get_restore_points(self, task_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all restore points, optionally filtered by task"""
        points = list(self.restore_points.values())
        
        if task_id:
            points = [p for p in points if p["task_id"] == task_id]
        
        return sorted(points, key=lambda x: x["timestamp"], reverse=True)
    
    def cleanup_old_restore_points(self, days: int = 7):
        """Clean up restore points older than specified days"""
        from datetime import timedelta
        
        cutoff = datetime.now() - timedelta(days=days)
        
        to_remove = []
        for point_id, point in self.restore_points.items():
            point_time = datetime.fromisoformat(point["timestamp"])
            if point_time < cutoff:
                to_remove.append(point_id)
        
        for point_id in to_remove:
            del self.restore_points[point_id]
            logger.info(f"Cleaned up old restore point: {point_id}")
        
        return len(to_remove)


# Global instance
rollback_manager = RollbackManager()
