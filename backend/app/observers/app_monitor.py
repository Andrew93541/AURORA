"""
Application Monitor
Tracks running applications and usage patterns
"""
import psutil
import asyncio
from typing import Dict, List, Optional, Set
from datetime import datetime
from loguru import logger

from app.core.message_bus import message_bus
from app.db.database import db
from app.db.models import Event, EventType


class AppMonitor:
    """
    Application monitoring service
    Tracks process launches, terminations, and usage
    """
    
    def __init__(self, poll_interval: int = 5):
        """
        Initialize app monitor
        
        Args:
            poll_interval: Seconds between polls
        """
        self.poll_interval = poll_interval
        self.running = False
        self.known_processes: Set[int] = set()
        self.app_stats: Dict[str, Dict] = {}
        self._task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start monitoring"""
        if self.running:
            logger.warning("App monitor already running")
            return
        
        self.running = True
        
        # Initialize with current processes
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                self.known_processes.add(proc.info['pid'])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Start monitoring task
        self._task = asyncio.create_task(self._monitor_loop())
        
        logger.success("App monitor started")
    
    async def stop(self):
        """Stop monitoring"""
        if not self.running:
            return
        
        self.running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        logger.info("App monitor stopped")
    
    async def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                await self._check_processes()
                await asyncio.sleep(self.poll_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in app monitor loop: {e}")
    
    async def _check_processes(self):
        """Check for new/terminated processes"""
        current_processes = set()
        
        for proc in psutil.process_iter(['pid', 'name', 'create_time']):
            try:
                pid = proc.info['pid']
                name = proc.info['name']
                
                current_processes.add(pid)
                
                # New process detected
                if pid not in self.known_processes:
                    await self._handle_app_launch(pid, name, proc.info['create_time'])
                
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Detect terminated processes
        terminated = self.known_processes - current_processes
        for pid in terminated:
            await self._handle_app_close(pid)
        
        # Update known processes
        self.known_processes = current_processes
    
    async def _handle_app_launch(self, pid: int, name: str, create_time: float):
        """Handle application launch event"""
        event_data = {
            "pid": pid,
            "app_name": name,
            "create_time": datetime.fromtimestamp(create_time).isoformat(),
            "action": "launch"
        }
        
        # Log to database
        await db.events.insert_one(
            Event(
                event_type=EventType.APP_LAUNCH,
                source="app_monitor",
                data=event_data
            ).model_dump(by_alias=True, exclude={"id"})
        )
        
        # Publish to message bus
        await message_bus.publish(
            topic="system.app_launch",
            sender="app_monitor",
            data=event_data
        )
        
        # Update stats
        if name not in self.app_stats:
            self.app_stats[name] = {
                "launch_count": 0,
                "total_runtime": 0,
                "last_launched": None
            }
        
        self.app_stats[name]["launch_count"] += 1
        self.app_stats[name]["last_launched"] = datetime.utcnow().isoformat()
        
        logger.debug(f"App launched: {name} (PID: {pid})")
    
    async def _handle_app_close(self, pid: int):
        """Handle application close event"""
        event_data = {
            "pid": pid,
            "action": "close"
        }
        
        # Log to database
        await db.events.insert_one(
            Event(
                event_type=EventType.APP_LAUNCH,  # Same type, different action
                source="app_monitor",
                data=event_data
            ).model_dump(by_alias=True, exclude={"id"})
        )
        
        # Publish to message bus
        await message_bus.publish(
            topic="system.app_close",
            sender="app_monitor",
            data=event_data
        )
        
        logger.debug(f"App closed: PID {pid}")
    
    def get_app_stats(self) -> Dict[str, Dict]:
        """Get application usage statistics"""
        return self.app_stats.copy()
    
    def get_running_apps(self) -> List[Dict[str, any]]:
        """Get list of currently running applications"""
        apps = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                apps.append({
                    "pid": proc.info['pid'],
                    "name": proc.info['name'],
                    "cpu_percent": proc.info['cpu_percent'],
                    "memory_percent": proc.info['memory_percent']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return apps


# Global app monitor instance
app_monitor = AppMonitor()
