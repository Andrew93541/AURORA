"""
Enhanced main.py with better error handling and startup checks
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
import sys

from app.core.config import settings
from app.db.database import db
from app.core.message_bus import message_bus
from app.api import tasks, agents, system, ml, planning, execution
from app.agents.trainer_agent import trainer_agent


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> | <level>{message}</level>",
    level=settings.log_level
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager with error handling"""
    # Startup
    logger.info("Starting AURORA backend...")
    
    try:
        # Connect to MongoDB
        await db.connect()
        logger.success("✓ MongoDB connected")
    except Exception as e:
        logger.error(f"✗ MongoDB connection failed: {e}")
        logger.warning("Backend will start but database features won't work")
    
    try:
        # Start message bus
        await message_bus.start_processing()
        logger.success("✓ Message bus started")
    except Exception as e:
        logger.error(f"✗ Message bus failed: {e}")
    
    try:
        # Load learned patterns
        await trainer_agent.load_patterns()
        logger.success("✓ Trainer patterns loaded")
    except Exception as e:
        logger.warning(f"⚠ Could not load patterns: {e}")
    
    # Start system observers (Phase 2)
    try:
        from app.observers.file_watcher import file_watcher
        from app.observers.app_monitor import app_monitor
        
        # Watch user folders
        file_watcher.watch_user_folders()
        file_watcher.start()
        
        # Start app monitoring
        await app_monitor.start()
        
        logger.success("✓ System observers started")
    except Exception as e:
        logger.warning(f"⚠ Observers not started: {e}")
    
    logger.success("="*50)
    logger.success("AURORA backend started successfully!")
    logger.success(f"API available at: http://{settings.api_host}:{settings.api_port}")
    logger.success(f"Docs available at: http://{settings.api_host}:{settings.api_port}/docs")
    logger.success("="*50)
    
    yield
    
    # Shutdown
    logger.info("Shutting down AURORA backend...")
    
    # Stop observers
    try:
        from app.observers.file_watcher import file_watcher
        from app.observers.app_monitor import app_monitor
        
        file_watcher.stop()
        await app_monitor.stop()
        
        logger.info("✓ System observers stopped")
    except Exception as e:
        logger.warning(f"⚠ Error stopping observers: {e}")
    
    # Stop message bus
    try:
        await message_bus.stop_processing()
        logger.info("✓ Message bus stopped")
    except Exception as e:
        logger.warning(f"⚠ Error stopping message bus: {e}")
    
    # Disconnect from MongoDB
    try:
        await db.disconnect()
        logger.info("✓ MongoDB disconnected")
    except Exception as e:
        logger.warning(f"⚠ Error disconnecting MongoDB: {e}")
    
    logger.info("AURORA backend shut down")


# Create FastAPI app
app = FastAPI(
    title="AURORA API",
    description="Sentient Desktop OS-Layer - Multi-Agent AI System",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)


# CORS middleware for Electron frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(tasks.router)
app.include_router(agents.router)
app.include_router(system.router)
app.include_router(ml.router)
app.include_router(planning.router)
app.include_router(execution.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AURORA",
        "description": "Sentient Desktop OS-Layer",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "health": "/system/health"
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    Broadcasts all message bus events to connected clients
    """
    await websocket.accept()
    
    # Add to message bus
    message_bus.add_websocket(websocket)
    
    logger.info("WebSocket client connected")
    
    try:
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
            
            # Echo back for now (can add more logic later)
            await websocket.send_json({
                "type": "echo",
                "data": data
            })
            
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
        message_bus.remove_websocket(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        message_bus.remove_websocket(websocket)


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting AURORA with uvicorn...")
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower()
    )
