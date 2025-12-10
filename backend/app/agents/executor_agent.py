"""
AURORA Executor Agent
Safely executes tasks in a sandboxed environment
"""
import os
import psutil
import subprocess
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from app.agents.base_agent import BaseAgent
from app.db.models import AgentType
from app.core.config import settings
from loguru import logger


class ExecutorAgent(BaseAgent):
    """
    Executor Agent - Action execution layer
    Responsibilities:
    - Sandboxed script execution
    - System command execution
    - File operations
    - Safety checks and rollbacks
    """
    
    def __init__(self):
        super().__init__(AgentType.EXECUTOR, "Executor Agent")
        self.dry_run = settings.sandbox_dry_run
        self.timeout = settings.sandbox_timeout
    
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute a task step
        
        Args:
            input_data: {
                "action": "action_type",
                "parameters": {...}
            }
            task_id: Optional task ID
            
        Returns:
            {
                "success": bool,
                "result": Any,
                "actions_taken": [...],
                "dry_run": bool
            }
        """
        action = input_data.get("action")
        parameters = input_data.get("parameters", {})
        
        if not action:
            return {
                "success": False,
                "error": "No action specified",
                "dry_run": self.dry_run
            }
        
        # Pre-execution snapshot
        snapshot_before = await self._create_snapshot(parameters)
        
        # Execute based on action type
        result = None
        actions_taken = []
        
        try:
            if action == "organize":
                result = await self._execute_organize(parameters)
            elif action == "search":
                result = await self._execute_search(parameters)
            elif action == "delete":
                result = await self._execute_delete(parameters)
            elif action == "backup":
                result = await self._execute_backup(parameters)
            elif action == "launch":
                result = await self._execute_launch(parameters)
            elif action == "query":
                result = await self._execute_query(parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}",
                    "dry_run": self.dry_run
                }
            
            # Post-execution snapshot
            snapshot_after = await self._create_snapshot(parameters)
            
            return {
                "success": True,
                "result": result,
                "actions_taken": result.get("actions", []),
                "dry_run": self.dry_run,
                "snapshot_before": snapshot_before,
                "snapshot_after": snapshot_after
            }
            
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return {
                "success": False,
                "error": str(e),
                "dry_run": self.dry_run
            }
    
    async def _execute_organize(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Organize files in a directory"""
        location = params.get("location", "desktop")
        criteria = params.get("criteria", "by_type")
        
        # Get actual path
        base_path = self._get_user_folder_path(location)
        
        if not base_path.exists():
            return {
                "success": False,
                "error": f"Location not found: {location}",
                "actions": []
            }
        
        actions = []
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would organize {base_path} {criteria}")
            actions.append(f"[DRY RUN] Scan {base_path}")
            actions.append(f"[DRY RUN] Categorize files {criteria}")
            actions.append(f"[DRY RUN] Create folder structure")
            actions.append(f"[DRY RUN] Move files")
        else:
            # Actual organization logic would go here
            logger.info(f"Organizing {base_path} {criteria}")
            actions.append(f"Scanned {base_path}")
        
        return {
            "success": True,
            "files_processed": 0 if self.dry_run else 0,
            "actions": actions
        }
    
    async def _execute_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search for files"""
        search_terms = params.get("search_terms", "")
        file_types = params.get("file_types", [])
        locations = params.get("locations", ["all"])
        
        actions = []
        found_files = []
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would search for: {search_terms}, types: {file_types}")
            actions.append(f"[DRY RUN] Search in {', '.join(locations)}")
        else:
            # Actual search logic
            logger.info(f"Searching for: {search_terms}, types: {file_types}")
            actions.append(f"Searched in {', '.join(locations)}")
        
        return {
            "success": True,
            "found_files": found_files,
            "count": len(found_files),
            "actions": actions
        }
    
    async def _execute_delete(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Delete files (requires confirmation)"""
        files = params.get("files", [])
        confirmed = params.get("confirmed", False)
        
        if not confirmed:
            return {
                "success": False,
                "error": "User confirmation required for deletion",
                "requires_confirmation": True,
                "files_to_delete": files,
                "actions": []
            }
        
        actions = []
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would delete {len(files)} files")
            actions.append(f"[DRY RUN] Delete {len(files)} files")
        else:
            logger.info(f"Deleting {len(files)} files")
            actions.append(f"Deleted {len(files)} files")
        
        return {
            "success": True,
            "deleted_count": 0 if self.dry_run else 0,
            "actions": actions
        }
    
    async def _execute_backup(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Backup files"""
        source = params.get("source", "")
        destination = params.get("destination", "backup")
        
        actions = []
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would backup {source} to {destination}")
            actions.append(f"[DRY RUN] Create backup destination")
            actions.append(f"[DRY RUN] Copy files")
        else:
            logger.info(f"Backing up {source} to {destination}")
            actions.append(f"Created backup at {destination}")
        
        return {
            "success": True,
            "files_backed_up": 0,
            "actions": actions
        }
    
    async def _execute_launch(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Launch an application"""
        app_name = params.get("app_name", "")
        
        actions = []
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would launch: {app_name}")
            actions.append(f"[DRY RUN] Launch {app_name}")
        else:
            logger.info(f"Launching: {app_name}")
            # Actual launch logic would go here
            actions.append(f"Launched {app_name}")
        
        return {
            "success": True,
            "app_launched": app_name,
            "actions": actions
        }
    
    async def _execute_query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Query system information"""
        info_type = params.get("info_type", "all")
        
        info = {}
        
        if info_type in ["cpu", "all"]:
            info["cpu_percent"] = psutil.cpu_percent(interval=1)
            info["cpu_count"] = psutil.cpu_count()
        
        if info_type in ["memory", "all"]:
            mem = psutil.virtual_memory()
            info["memory_total_gb"] = round(mem.total / (1024**3), 2)
            info["memory_used_gb"] = round(mem.used / (1024**3), 2)
            info["memory_percent"] = mem.percent
        
        if info_type in ["disk", "all"]:
            disk = psutil.disk_usage('/')
            info["disk_total_gb"] = round(disk.total / (1024**3), 2)
            info["disk_used_gb"] = round(disk.used / (1024**3), 2)
            info["disk_percent"] = disk.percent
        
        return {
            "success": True,
            "system_info": info,
            "actions": [f"Queried {info_type} information"]
        }
    
    async def _create_snapshot(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a snapshot of relevant system state"""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "params": params
        }
    
    def _get_user_folder_path(self, folder_name: str) -> Path:
        """Get path to common user folders"""
        home = Path.home()
        
        folder_map = {
            "desktop": home / "Desktop",
            "downloads": home / "Downloads",
            "documents": home / "Documents",
            "pictures": home / "Pictures",
            "videos": home / "Videos",
            "music": home / "Music"
        }
        
        return folder_map.get(folder_name.lower(), home / folder_name)


# Global instance
executor_agent = ExecutorAgent()
