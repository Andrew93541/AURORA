"""
AURORA Message Bus
In-process asyncio pub/sub for agent communication
"""
import asyncio
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from loguru import logger
from collections import defaultdict


@dataclass
class Message:
    """Message structure for inter-agent communication"""
    topic: str
    sender: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    message_id: Optional[str] = None
    correlation_id: Optional[str] = None  # For tracking related messages


class MessageBus:
    """
    Local event-driven message bus for agent communication
    Uses asyncio for non-blocking pub/sub
    """
    
    def __init__(self):
        # Topic -> List of subscriber callbacks
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        
        # Message queue for processing
        self._queue: asyncio.Queue = asyncio.Queue()
        
        # WebSocket connections for real-time UI updates
        self._websocket_connections: List[Any] = []
        
        # Message history (limited to last 1000 messages)
        self._message_history: List[Message] = []
        self._max_history = 1000
        
        # Processing task
        self._processing_task: Optional[asyncio.Task] = None
        
        logger.info("Message bus initialized")
    
    def subscribe(self, topic: str, callback: Callable):
        """
        Subscribe to a topic
        
        Args:
            topic: Topic name (e.g., "task.created", "agent.perception.completed")
            callback: Async function to call when message is published
        """
        self._subscribers[topic].append(callback)
        logger.debug(f"Subscribed to topic: {topic}")
    
    def unsubscribe(self, topic: str, callback: Callable):
        """Unsubscribe from a topic"""
        if topic in self._subscribers and callback in self._subscribers[topic]:
            self._subscribers[topic].remove(callback)
            logger.debug(f"Unsubscribed from topic: {topic}")
    
    async def publish(self, topic: str, sender: str, data: Dict[str, Any], 
                     correlation_id: Optional[str] = None):
        """
        Publish a message to a topic
        
        Args:
            topic: Topic name
            sender: Name of the sender (agent or system)
            data: Message payload
            correlation_id: Optional ID to track related messages
        """
        message = Message(
            topic=topic,
            sender=sender,
            data=data,
            correlation_id=correlation_id
        )
        
        # Add to queue for processing
        await self._queue.put(message)
        
        # Add to history
        self._add_to_history(message)
        
        logger.debug(f"Published message to topic '{topic}' from '{sender}'")
    
    async def start_processing(self):
        """Start the message processing loop"""
        if self._processing_task is None or self._processing_task.done():
            self._processing_task = asyncio.create_task(self._process_messages())
            logger.info("Message bus processing started")
    
    async def stop_processing(self):
        """Stop the message processing loop"""
        if self._processing_task and not self._processing_task.done():
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass
            logger.info("Message bus processing stopped")
    
    async def _process_messages(self):
        """Process messages from the queue"""
        while True:
            try:
                message = await self._queue.get()
                await self._dispatch_message(message)
                self._queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    async def _dispatch_message(self, message: Message):
        """Dispatch message to all subscribers"""
        # Get exact topic subscribers
        subscribers = self._subscribers.get(message.topic, [])
        
        # Get wildcard subscribers (e.g., "agent.*")
        wildcard_topic = message.topic.rsplit('.', 1)[0] + '.*'
        subscribers.extend(self._subscribers.get(wildcard_topic, []))
        
        # Call all subscribers
        for callback in subscribers:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(message)
                else:
                    callback(message)
            except Exception as e:
                logger.error(f"Error in subscriber callback for topic '{message.topic}': {e}")
        
        # Broadcast to WebSocket connections
        await self._broadcast_to_websockets(message)
    
    async def _broadcast_to_websockets(self, message: Message):
        """Broadcast message to all connected WebSocket clients"""
        if not self._websocket_connections:
            return
        
        # Prepare message for WebSocket
        ws_message = {
            "type": "message_bus",
            "topic": message.topic,
            "sender": message.sender,
            "data": message.data,
            "timestamp": message.timestamp.isoformat()
        }
        
        # Send to all connections
        disconnected = []
        for ws in self._websocket_connections:
            try:
                await ws.send_json(ws_message)
            except Exception as e:
                logger.warning(f"Failed to send to WebSocket: {e}")
                disconnected.append(ws)
        
        # Remove disconnected clients
        for ws in disconnected:
            self._websocket_connections.remove(ws)
    
    def add_websocket(self, websocket):
        """Add a WebSocket connection for real-time updates"""
        self._websocket_connections.append(websocket)
        logger.debug(f"WebSocket connection added. Total: {len(self._websocket_connections)}")
    
    def remove_websocket(self, websocket):
        """Remove a WebSocket connection"""
        if websocket in self._websocket_connections:
            self._websocket_connections.remove(websocket)
            logger.debug(f"WebSocket connection removed. Total: {len(self._websocket_connections)}")
    
    def _add_to_history(self, message: Message):
        """Add message to history with size limit"""
        self._message_history.append(message)
        if len(self._message_history) > self._max_history:
            self._message_history.pop(0)
    
    def get_history(self, topic: Optional[str] = None, limit: int = 100) -> List[Message]:
        """Get message history, optionally filtered by topic"""
        if topic:
            filtered = [m for m in self._message_history if m.topic == topic]
            return filtered[-limit:]
        return self._message_history[-limit:]


# Global message bus instance
message_bus = MessageBus()


async def get_message_bus() -> MessageBus:
    """Dependency injection for message bus"""
    return message_bus
