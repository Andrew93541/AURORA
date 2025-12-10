"""
File System Watcher
Monitors file system events using watchdog
"""
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from typing import Callable, List, Optional
from pathlib import Path
import asyncio
from datetime import datetime
from loguru import logger

from app.core.message_bus import message_bus
from app.db.database import db
from app.db.models import Event, EventType


class AuroraFileHandler(FileSystemEventHandler):
    """Custom file system event handler"""
    
    def __init__(self, callback: Optional[Callable] = None):
        super().__init__()
        self.callback = callback
        self.event_queue = asyncio.Queue()
    
    def on_any_event(self, event: FileSystemEvent):
        """Handle any file system event"""
        if event.is_directory:
            return
        
        # Filter out temporary files
        if any(pattern in event.src_path for pattern in ['.tmp', '~', '.swp']):
            return
        
        # Add to queue for async processing
        asyncio.create_task(self.event_queue.put(event))
    
    async def process_events(self):
        """Process events from queue"""
        while True:
            try:
                event = await self.event_queue.get()
                await self._handle_event(event)
            except Exception as e:
                logger.error(f"Error processing file event: {e}")
    
    async def _handle_event(self, event: FileSystemEvent):
        """Handle a single file system event"""
        event_data = {
            "event_type": event.event_type,
            "src_path": event.src_path,
            "is_directory": event.is_directory,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if hasattr(event, 'dest_path'):
            event_data["dest_path"] = event.dest_path
        
        # Log to database
        await db.events.insert_one(
            Event(
                event_type=EventType.FILE_CHANGE,
                source="file_watcher",
                data=event_data
            ).model_dump(by_alias=True, exclude={"id"})
        )
        
        # Publish to message bus
        await message_bus.publish(
            topic="system.file_change",
            sender="file_watcher",
            data=event_data
        )
        
        logger.debug(f"File event: {event.event_type} - {event.src_path}")
        
        # Call custom callback if provided
        if self.callback:
            await self.callback(event_data)


class FileWatcher:
    """
    File system watcher service
    Monitors specified directories for changes
    """
    
    def __init__(self):
        self.observer = Observer()
        self.handlers = {}
        self.watched_paths = []
        self.running = False
    
    def watch_directory(
        self,
        path: str,
        recursive: bool = True,
        callback: Optional[Callable] = None
    ):
        """
        Start watching a directory
        
        Args:
            path: Directory path to watch
            recursive: Watch subdirectories
            callback: Optional callback for events
        """
        path_obj = Path(path)
        
        if not path_obj.exists():
            logger.warning(f"Path does not exist: {path}")
            return
        
        if not path_obj.is_dir():
            logger.warning(f"Path is not a directory: {path}")
            return
        
        # Create handler
        handler = AuroraFileHandler(callback=callback)
        
        # Schedule observer
        self.observer.schedule(handler, str(path_obj), recursive=recursive)
        
        self.handlers[str(path_obj)] = handler
        self.watched_paths.append(str(path_obj))
        
        logger.info(f"Watching directory: {path} (recursive={recursive})")
    
    def watch_user_folders(self):
        """Watch common user folders"""
        home = Path.home()
        
        folders_to_watch = [
            home / "Desktop",
            home / "Downloads",
            home / "Documents",
            home / "Pictures",
            home / "Videos"
        ]
        
        for folder in folders_to_watch:
            if folder.exists():
                self.watch_directory(str(folder), recursive=False)
    
    def start(self):
        """Start the file watcher"""
        if self.running:
            logger.warning("File watcher already running")
            return
        
        self.observer.start()
        self.running = True
        
        # Start event processing for all handlers
        for handler in self.handlers.values():
            asyncio.create_task(handler.process_events())
        
        logger.success("File watcher started")
    
    def stop(self):
        """Stop the file watcher"""
        if not self.running:
            return
        
        self.observer.stop()
        self.observer.join()
        self.running = False
        
        logger.info("File watcher stopped")
    
    def get_watched_paths(self) -> List[str]:
        """Get list of watched paths"""
        return self.watched_paths.copy()


# Global file watcher instance
file_watcher = FileWatcher()
