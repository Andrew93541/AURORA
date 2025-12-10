"""
AURORA Configuration Management
Centralized settings using Pydantic for type safety and validation
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # MongoDB Configuration
    mongodb_url: str = Field(default="mongodb://localhost:27017", description="MongoDB connection URL")
    mongodb_db_name: str = Field(default="aurora", description="MongoDB database name")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_reload: bool = Field(default=True, description="Enable auto-reload in development")
    
    # Security
    secret_key: str = Field(default="dev-secret-key-change-in-production", description="Secret key for JWT")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    
    # Optional: OpenAI (for future use)
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key (optional)")
    
    # Sandbox Configuration
    sandbox_enabled: bool = Field(default=True, description="Enable sandbox execution")
    sandbox_dry_run: bool = Field(default=True, description="Dry run mode (no actual execution)")
    sandbox_timeout: int = Field(default=30, description="Sandbox execution timeout in seconds")
    
    # Agent Configuration
    agent_perception_enabled: bool = Field(default=True, description="Enable Perception Agent")
    agent_planner_enabled: bool = Field(default=True, description="Enable Planner Agent")
    agent_executor_enabled: bool = Field(default=True, description="Enable Executor Agent")
    agent_evaluator_enabled: bool = Field(default=True, description="Enable Evaluator Agent")
    agent_trainer_enabled: bool = Field(default=True, description="Enable Trainer Agent")
    
    @property
    def mongodb_connection_string(self) -> str:
        """Get full MongoDB connection string"""
        return self.mongodb_url
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.api_reload


# Global settings instance
settings = Settings()
