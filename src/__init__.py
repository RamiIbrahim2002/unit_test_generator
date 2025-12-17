"""
Agent-AI: Automatic test generation from Git repositories.

This package provides tools for analyzing Git repositories and generating
unit tests using LLM-powered analysis.
"""

from src.config import get_settings, logger, Settings

__all__ = ["get_settings", "logger", "Settings"]
__version__ = "1.0.0"

