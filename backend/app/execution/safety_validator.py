"""
Safety Validator
Pre-execution safety checks for operations
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
import psutil
from loguru import logger


class SafetyValidator:
    """
    Validates operations for safety before execution
    Prevents dangerous operations and requires user confirmation
    """
    
    def __init__(self):
        """Initialize safety validator"""
        # Protected system paths
        self.protected_paths = [
            Path("C:/Windows"),
            Path("C:/Program Files"),
            Path("C:/Program Files (x86)"),
            Path("/System"),
            Path("/Library"),
            Path("/usr"),
            Path("/bin"),
            Path("/sbin"),
        ]
        
        logger.info("Safety validator initialized")
    
    def validate_operation(
        self,
        operation_type: str,
        path: Path,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Validate an operation for safety
        
        Args:
            operation_type: Type of operation
            path: Path being operated on
            **kwargs: Additional operation parameters
            
        Returns:
            Validation result with safety assessment
        """
        result = {
            "safe": True,
            "warnings": [],
            "requires_confirmation": False,
            "blocked": False,
            "reason": None
        }
        
        # Check if path is protected
        if self._is_protected_path(path):
            result["safe"] = False
            result["blocked"] = True
            result["reason"] = f"Path is protected: {path}"
            logger.warning(f"Blocked operation on protected path: {path}")
            return result
        
        # Check permissions
        if not self._check_permissions(path, operation_type):
            result["safe"] = False
            result["blocked"] = True
            result["reason"] = "Insufficient permissions"
            return result
        
        # Check disk space for write operations
        if operation_type in ["copy", "create", "backup"]:
            space_check = self._check_disk_space(path)
            if not space_check["sufficient"]:
                result["warnings"].append(
                    f"Low disk space: {space_check['available_gb']:.1f}GB available"
                )
        
        # Destructive operations require confirmation
        if operation_type in ["delete", "move"]:
            result["requires_confirmation"] = True
            result["warnings"].append("Destructive operation - requires confirmation")
        
        # Check if deleting many files
        if operation_type == "delete":
            file_count = kwargs.get("file_count", 1)
            if file_count > 10:
                result["requires_confirmation"] = True
                result["warnings"].append(
                    f"Deleting {file_count} files - requires confirmation"
                )
        
        return result
    
    def _is_protected_path(self, path: Path) -> bool:
        """Check if path is in protected system directories"""
        try:
            path = path.resolve()
            for protected in self.protected_paths:
                if path.is_relative_to(protected):
                    return True
        except Exception:
            pass
        
        return False
    
    def _check_permissions(self, path: Path, operation: str) -> bool:
        """Check if we have necessary permissions"""
        try:
            if operation in ["read", "copy"]:
                return path.exists() and os.access(path, os.R_OK)
            elif operation in ["write", "create", "move"]:
                parent = path.parent
                return parent.exists() and os.access(parent, os.W_OK)
            elif operation == "delete":
                return path.exists() and os.access(path, os.W_OK)
        except Exception as e:
            logger.error(f"Permission check failed: {e}")
            return False
        
        return True
    
    def _check_disk_space(self, path: Path, required_gb: float = 1.0) -> Dict[str, Any]:
        """Check available disk space"""
        try:
            disk = psutil.disk_usage(str(path.parent))
            available_gb = disk.free / (1024 ** 3)
            
            return {
                "sufficient": available_gb > required_gb,
                "available_gb": available_gb,
                "required_gb": required_gb
            }
        except Exception as e:
            logger.error(f"Disk space check failed: {e}")
            return {"sufficient": True, "available_gb": 0, "required_gb": 0}
    
    def validate_batch_operation(
        self,
        operations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Validate a batch of operations"""
        result = {
            "safe": True,
            "total_operations": len(operations),
            "safe_operations": 0,
            "unsafe_operations": 0,
            "requires_confirmation": False,
            "warnings": [],
            "blocked_operations": []
        }
        
        for i, op in enumerate(operations):
            validation = self.validate_operation(
                op["type"],
                Path(op["path"]),
                **op.get("params", {})
            )
            
            if validation["blocked"]:
                result["unsafe_operations"] += 1
                result["blocked_operations"].append({
                    "index": i,
                    "operation": op,
                    "reason": validation["reason"]
                })
            else:
                result["safe_operations"] += 1
            
            if validation["requires_confirmation"]:
                result["requires_confirmation"] = True
            
            result["warnings"].extend(validation["warnings"])
        
        result["safe"] = result["unsafe_operations"] == 0
        
        return result


# Global instance
safety_validator = SafetyValidator()
