"""
AURORA Database Connection Manager
Async MongoDB client using Motor
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from loguru import logger
from app.core.config import settings


class Database:
    """MongoDB connection manager"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None
    
    async def connect(self):
        """Connect to MongoDB"""
        try:
            logger.info(f"Connecting to MongoDB at {settings.mongodb_url}")
            self.client = AsyncIOMotorClient(
                settings.mongodb_connection_string,
                serverSelectionTimeoutMS=5000
            )
            
            # Test connection
            await self.client.admin.command('ping')
            
            self.db = self.client[settings.mongodb_db_name]
            logger.success(f"Connected to MongoDB database: {settings.mongodb_db_name}")
            
            # Create indexes
            await self._create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")
    
    async def _create_indexes(self):
        """Create database indexes for performance"""
        try:
            # Tasks indexes
            await self.db.tasks.create_index("status")
            await self.db.tasks.create_index("created_at")
            
            # Events indexes
            await self.db.events.create_index("event_type")
            await self.db.events.create_index("timestamp")
            await self.db.events.create_index("processed")
            
            # Agent logs indexes
            await self.db.agent_logs.create_index("task_id")
            await self.db.agent_logs.create_index("agent_type")
            await self.db.agent_logs.create_index("timestamp")
            
            # Audit trail indexes
            await self.db.audit_trail.create_index("task_id")
            await self.db.audit_trail.create_index("timestamp")
            
            # Scripts indexes
            await self.db.scripts.create_index("task_id")
            await self.db.scripts.create_index("status")
            
            # Metrics indexes
            await self.db.metrics.create_index("task_id")
            await self.db.metrics.create_index("metric_type")
            await self.db.metrics.create_index("timestamp")
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.warning(f"Error creating indexes: {e}")
    
    async def health_check(self) -> bool:
        """Check if database connection is healthy"""
        try:
            await self.client.admin.command('ping')
            return True
        except Exception:
            return False
    
    # Collection accessors
    @property
    def users(self):
        return self.db.users
    
    @property
    def events(self):
        return self.db.events
    
    @property
    def tasks(self):
        return self.db.tasks
    
    @property
    def agent_logs(self):
        return self.db.agent_logs
    
    @property
    def audit_trail(self):
        return self.db.audit_trail
    
    @property
    def scripts(self):
        return self.db.scripts
    
    @property
    def models_meta(self):
        return self.db.models_meta
    
    @property
    def metrics(self):
        return self.db.metrics


# Global database instance
db = Database()


async def get_database() -> Database:
    """Dependency injection for database"""
    return db
