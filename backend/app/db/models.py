"""
AURORA Database Models
Pydantic models for MongoDB collections
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentType(str, Enum):
    """Agent types in the system"""
    PERCEPTION = "perception"
    PLANNER = "planner"
    EXECUTOR = "executor"
    EVALUATOR = "evaluator"
    TRAINER = "trainer"


class EventType(str, Enum):
    """System event types"""
    USER_COMMAND = "user_command"
    FILE_CHANGE = "file_change"
    APP_LAUNCH = "app_launch"
    SYSTEM_NOTIFICATION = "system_notification"
    SCHEDULED_TASK = "scheduled_task"


# ============================================================================
# User Model
# ============================================================================

class User(BaseModel):
    """User profile and preferences"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    username: str
    email: Optional[str] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Event Model
# ============================================================================

class Event(BaseModel):
    """System events and observations"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    event_type: EventType
    source: str  # e.g., "user_input", "file_watcher", "system"
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    processed: bool = False
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Task Model
# ============================================================================

class TaskStep(BaseModel):
    """Individual step in a task"""
    step_number: int
    description: str
    agent: AgentType
    status: TaskStatus = TaskStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class Task(BaseModel):
    """Task definition and execution tracking"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_command: str
    intent: Optional[str] = None
    slots: Dict[str, Any] = Field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    steps: List[TaskStep] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Agent Log Model
# ============================================================================

class AgentLog(BaseModel):
    """Individual agent execution logs"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    task_id: Optional[PyObjectId] = None
    agent_type: AgentType
    action: str
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None  # 0.0 to 1.0
    execution_time_ms: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error: Optional[str] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Audit Trail Model
# ============================================================================

class AuditTrail(BaseModel):
    """Complete audit history for compliance and debugging"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    task_id: Optional[PyObjectId] = None
    action: str
    actor: str  # "user" or agent name
    details: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Script Model
# ============================================================================

class ScriptStatus(str, Enum):
    """Script execution status"""
    PROPOSED = "proposed"
    APPROVED = "approved"
    EXECUTED = "executed"
    REJECTED = "rejected"


class Script(BaseModel):
    """Proposed and executed scripts"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    task_id: Optional[PyObjectId] = None
    name: str
    description: str
    code: str
    language: str = "python"
    status: ScriptStatus = ScriptStatus.PROPOSED
    proposed_by: AgentType
    proposed_at: datetime = Field(default_factory=datetime.utcnow)
    executed_at: Optional[datetime] = None
    execution_result: Optional[Dict[str, Any]] = None
    user_approved: bool = False
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Model Metadata
# ============================================================================

class ModelMeta(BaseModel):
    """ML model versioning and metadata"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    model_name: str
    model_type: str  # e.g., "intent_classifier", "slot_extractor"
    version: str
    file_path: str
    metrics: Dict[str, float] = Field(default_factory=dict)
    training_data_size: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============================================================================
# Metrics Model
# ============================================================================

class Metric(BaseModel):
    """Performance and learning metrics"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    task_id: Optional[PyObjectId] = None
    metric_type: str  # e.g., "task_completion", "agent_performance", "system_health"
    name: str
    value: float
    unit: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
