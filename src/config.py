"""
Configuration module for Agent-AI application.
Uses Pydantic for settings validation and environment variable management.
"""

import logging
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # OpenAI Configuration
    openai_api_key: str = Field(..., description="OpenAI API key for LLM access")
    openai_model: str = Field(default="gpt-4o-mini", description="OpenAI model to use")
    openai_temperature: float = Field(default=0.7, ge=0.0, le=2.0)

    # Server Configuration
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000, ge=1, le=65535)
    debug: bool = Field(default=False)

    # CORS Configuration
    cors_origins: list[str] = Field(default=["http://localhost:8000", "http://127.0.0.1:8000"])
    cors_allow_credentials: bool = Field(default=True)

    # Repository Configuration
    repo_clone_dir: str = Field(default="repo", description="Directory to clone repos into")
    git_timeout: int = Field(default=30, ge=5, le=120, description="Git operation timeout in seconds")

    # LangSmith Tracing (optional)
    langchain_tracing_v2: Optional[str] = Field(default=None)
    langchain_api_key: Optional[str] = Field(default=None)

    @field_validator("openai_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        if not v or not v.startswith("sk-"):
            raise ValueError("Invalid OpenAI API key format. Must start with 'sk-'")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.
    Uses lru_cache to ensure settings are loaded only once.
    """
    return Settings()


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Configure application-wide logging.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    
    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    return logging.getLogger("agent-ai")


# Initialize logger
logger = setup_logging("INFO")

