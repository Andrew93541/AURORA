"""
AURORA Base Agent
Abstract base class for all agents in the system
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger
from app.core.message_bus import message_bus, Message
from app.db.database import db
from app.db.models import AgentType, AgentLog


class BaseAgent(ABC):
    """
    Base class for all AURORA agents
    Provides common functionality for logging, messaging, and state management
    """
    
    def __init__(self, agent_type: AgentType, name: str):
        self.agent_type = agent_type
        self.name = name
        self.enabled = True
        self._state: Dict[str, Any] = {}
        
        logger.info(f"Initialized {self.name} ({self.agent_type.value})")
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process input and return output
        Must be implemented by all agents
        
        Args:
            input_data: Input data for the agent
            task_id: Optional task ID for tracking
            
        Returns:
            Output data from the agent
        """
        pass
    
    async def execute(self, input_data: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute the agent with logging and error handling
        
        Args:
            input_data: Input data for the agent
            task_id: Optional task ID for tracking
            
        Returns:
            Output data from the agent
        """
        start_time = datetime.utcnow()
        
        try:
            logger.info(f"[{self.name}] Starting execution")
            
            # Process the input
            output_data = await self.process(input_data, task_id)
            
            # Calculate execution time
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            # Log to database
            await self._log_execution(
                task_id=task_id,
                action="process",
                input_data=input_data,
                output_data=output_data,
                execution_time_ms=execution_time,
                confidence=output_data.get("confidence")
            )
            
            # Publish completion event
            await message_bus.publish(
                topic=f"agent.{self.agent_type.value}.completed",
                sender=self.name,
                data={
                    "task_id": task_id,
                    "output": output_data,
                    "execution_time_ms": execution_time
                },
                correlation_id=task_id
            )
            
            logger.success(f"[{self.name}] Completed in {execution_time:.2f}ms")
            
            return output_data
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            
            # Log error to database
            await self._log_execution(
                task_id=task_id,
                action="process",
                input_data=input_data,
                error=str(e)
            )
            
            # Publish error event
            await message_bus.publish(
                topic=f"agent.{self.agent_type.value}.error",
                sender=self.name,
                data={
                    "task_id": task_id,
                    "error": str(e)
                },
                correlation_id=task_id
            )
            
            raise
    
    async def _log_execution(
        self,
        task_id: Optional[str],
        action: str,
        input_data: Dict[str, Any],
        output_data: Optional[Dict[str, Any]] = None,
        execution_time_ms: Optional[float] = None,
        confidence: Optional[float] = None,
        error: Optional[str] = None
    ):
        """Log agent execution to database"""
        try:
            log_entry = AgentLog(
                task_id=task_id,
                agent_type=self.agent_type,
                action=action,
                input_data=input_data,
                output_data=output_data,
                execution_time_ms=execution_time_ms,
                confidence=confidence,
                error=error
            )
            
            await db.agent_logs.insert_one(log_entry.model_dump(by_alias=True, exclude={"id"}))
            
        except Exception as e:
            logger.warning(f"Failed to log agent execution: {e}")
    
    def set_state(self, key: str, value: Any):
        """Set agent state"""
        self._state[key] = value
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get agent state"""
        return self._state.get(key, default)
    
    def clear_state(self):
        """Clear agent state"""
        self._state.clear()
    
    async def subscribe_to_events(self, topic: str, callback):
        """Subscribe to message bus events"""
        message_bus.subscribe(topic, callback)
        logger.debug(f"[{self.name}] Subscribed to topic: {topic}")
    
    async def publish_event(self, topic: str, data: Dict[str, Any], correlation_id: Optional[str] = None):
        """Publish event to message bus"""
        await message_bus.publish(
            topic=topic,
            sender=self.name,
            data=data,
            correlation_id=correlation_id
        )
