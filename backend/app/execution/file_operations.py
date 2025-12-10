"""
File Operations Engine
Safe file operation handlers with validation and progress tracking
"""
import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from loguru import logger
import hashlib


class FileOperations:
    """
    Safe file operation handlers
    Supports move, copy, delete with validation and rollback
    """
    
    def __init__(self):
        """Initialize file operations"""
        self.operations_log: List[Dict[str, Any]] = []
        self.dry_run = True  # Default to dry-run for safety
        logger.info(f"File operations initialized (dry_run={self.dry_run})")
    
    def set_dry_run(self, enabled: bool):
        """Toggle dry-run mode"""
        self.dry_run = enabled
        logger.info(f"Dry-run mode: {'enabled' if enabled else 'disabled'}")
    
    def move_file(
        self,
        source: Path,
        destination: Path,
        create_backup: bool = True,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Move file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            create_backup: Create backup before moving
            progress_callback: Optional progress callback
            
        Returns:
            Operation result
        """
        result = {
            "operation": "move",
            "source": str(source),
            "destination": str(destination),
            "success": False,
            "dry_run": self.dry_run,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Validate source exists
            if not source.exists():
                raise FileNotFoundError(f"Source not found: {source}")
            
            # Validate source is a file
            if not source.is_file():
                raise ValueError(f"Source is not a file: {source}")
            
            # Create destination directory if needed
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Handle destination exists
            if destination.exists():
                # Create backup or rename
                backup_path = self._get_backup_path(destination)
                result["backup_created"] = str(backup_path)
                
                if not self.dry_run:
                    shutil.copy2(destination, backup_path)
                    logger.debug(f"Created backup: {backup_path}")
            
            # Perform move
            if self.dry_run:
                logger.info(f"[DRY-RUN] Would move {source} -> {destination}")
                result["success"] = True
                result["message"] = "Dry-run: No actual changes made"
            else:
                shutil.move(str(source), str(destination))
                logger.info(f"Moved {source} -> {destination}")
                result["success"] = True
                result["message"] = "File moved successfully"
            
            # Log operation
            self.operations_log.append(result.copy())
            
            # Progress callback
            if progress_callback:
                progress_callback(result)
            
        except Exception as e:
            logger.error(f"Move operation failed: {e}")
            result["error"] = str(e)
            result["success"] = False
        
        return result
    
    def copy_file(
        self,
        source: Path,
        destination: Path,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Copy file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            progress_callback: Optional progress callback
            
        Returns:
            Operation result
        """
        result = {
            "operation": "copy",
            "source": str(source),
            "destination": str(destination),
            "success": False,
            "dry_run": self.dry_run,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Validate source exists
            if not source.exists():
                raise FileNotFoundError(f"Source not found: {source}")
            
            # Create destination directory
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Perform copy
            if self.dry_run:
                logger.info(f"[DRY-RUN] Would copy {source} -> {destination}")
                result["success"] = True
                result["message"] = "Dry-run: No actual changes made"
            else:
                shutil.copy2(str(source), str(destination))
                logger.info(f"Copied {source} -> {destination}")
                result["success"] = True
                result["message"] = "File copied successfully"
                
                # Verify copy
                if self._verify_file_integrity(source, destination):
                    result["verified"] = True
                else:
                    raise ValueError("Copy verification failed")
            
            # Log operation
            self.operations_log.append(result.copy())
            
            # Progress callback
            if progress_callback:
                progress_callback(result)
            
        except Exception as e:
            logger.error(f"Copy operation failed: {e}")
            result["error"] = str(e)
            result["success"] = False
        
        return result
    
    def delete_file(
        self,
        path: Path,
        create_backup: bool = True,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Delete file with optional backup
        
        Args:
            path: File path to delete
            create_backup: Create backup before deleting
            progress_callback: Optional progress callback
            
        Returns:
            Operation result
        """
        result = {
            "operation": "delete",
            "path": str(path),
            "success": False,
            "dry_run": self.dry_run,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Validate file exists
            if not path.exists():
                raise FileNotFoundError(f"File not found: {path}")
            
            # Create backup if requested
            if create_backup:
                backup_path = self._get_backup_path(path)
                result["backup_created"] = str(backup_path)
                
                if not self.dry_run:
                    shutil.copy2(path, backup_path)
                    logger.debug(f"Created backup: {backup_path}")
            
            # Perform delete
            if self.dry_run:
                logger.info(f"[DRY-RUN] Would delete {path}")
                result["success"] = True
                result["message"] = "Dry-run: No actual changes made"
            else:
                path.unlink()
                logger.info(f"Deleted {path}")
                result["success"] = True
                result["message"] = "File deleted successfully"
            
            # Log operation
            self.operations_log.append(result.copy())
            
            # Progress callback
            if progress_callback:
                progress_callback(result)
            
        except Exception as e:
            logger.error(f"Delete operation failed: {e}")
            result["error"] = str(e)
            result["success"] = False
        
        return result
    
    def create_directory(
        self,
        path: Path,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Create directory
        
        Args:
            path: Directory path to create
            progress_callback: Optional progress callback
            
        Returns:
            Operation result
        """
        result = {
            "operation": "create_directory",
            "path": str(path),
            "success": False,
            "dry_run": self.dry_run,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            if self.dry_run:
                logger.info(f"[DRY-RUN] Would create directory {path}")
                result["success"] = True
                result["message"] = "Dry-run: No actual changes made"
            else:
                path.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created directory {path}")
                result["success"] = True
                result["message"] = "Directory created successfully"
            
            # Log operation
            self.operations_log.append(result.copy())
            
            # Progress callback
            if progress_callback:
                progress_callback(result)
            
        except Exception as e:
            logger.error(f"Create directory failed: {e}")
            result["error"] = str(e)
            result["success"] = False
        
        return result
    
    def batch_move(
        self,
        operations: List[Dict[str, Path]],
        progress_callback: Optional[Callable] = None
    ) -> List[Dict[str, Any]]:
        """
        Batch move multiple files
        
        Args:
            operations: List of {source, destination} dicts
            progress_callback: Optional progress callback
            
        Returns:
            List of operation results
        """
        results = []
        total = len(operations)
        
        for i, op in enumerate(operations):
            source = op["source"]
            destination = op["destination"]
            
            # Progress callback
            if progress_callback:
                progress_callback({
                    "current": i + 1,
                    "total": total,
                    "percent": ((i + 1) / total) * 100
                })
            
            result = self.move_file(source, destination)
            results.append(result)
            
            # Stop on first error if not dry-run
            if not result["success"] and not self.dry_run:
                logger.error(f"Batch operation stopped at {i+1}/{total}")
                break
        
        return results
    
    def _get_backup_path(self, path: Path) -> Path:
        """Generate backup path with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = path.parent / ".aurora_backups"
        backup_dir.mkdir(exist_ok=True)
        
        return backup_dir / f"{path.stem}_{timestamp}{path.suffix}"
    
    def _verify_file_integrity(self, source: Path, destination: Path) -> bool:
        """Verify file integrity using checksums"""
        try:
            source_hash = self._calculate_checksum(source)
            dest_hash = self._calculate_checksum(destination)
            return source_hash == dest_hash
        except Exception as e:
            logger.error(f"Integrity verification failed: {e}")
            return False
    
    def _calculate_checksum(self, path: Path) -> str:
        """Calculate MD5 checksum of file"""
        md5 = hashlib.md5()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                md5.update(chunk)
        return md5.hexdigest()
    
    def get_operations_log(self) -> List[Dict[str, Any]]:
        """Get all logged operations"""
        return self.operations_log.copy()
    
    def clear_log(self):
        """Clear operations log"""
        count = len(self.operations_log)
        self.operations_log.clear()
        logger.info(f"Cleared {count} operations from log")


# Global instance
file_operations = FileOperations()
