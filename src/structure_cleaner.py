"""
Structure cleaner module.
Filters out non-relevant files and directories from project structure analysis.
"""

import re
from typing import Set

from src.config import logger


# Keywords indicating non-production code
FORBIDDEN_KEYWORDS: Set[str] = {
    "example",
    "exemple",
    "sample",
    "dummy",
    "placeholder",
}

# Files that are never relevant for test structure
FORBIDDEN_FILES: Set[str] = {
    "__init__.py",
    "index.ts",
    "index.js",
    "main.ts",
    "main.js",
    "polyfills.ts",
    "environment.ts",
    "setup.py",
    "requirements.txt",
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pom.xml",
    "build.gradle",
    "settings.gradle",
    ".gitignore",
    ".gitattributes",
    "Dockerfile",
    "docker-compose.yml",
    "Makefile",
}

# Extensions not relevant for test descriptions
FORBIDDEN_EXTENSIONS: Set[str] = {
    ".md",
    ".txt",
    ".json",
    ".yml",
    ".yaml",
    ".xml",
    ".env",
    ".properties",
    ".html",
    ".css",
    ".scss",
    ".lock",
    ".log",
    ".toml",
}

# Directories to completely ignore
FORBIDDEN_DIRS: Set[str] = {
    "node_modules",
    ".git",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "target",
    ".angular",
    ".nx",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
    "eggs",
    "*.egg-info",
}

# Regex patterns for comments (all languages)
COMMENT_PATTERNS: list[str] = [
    r"^\s*#.*$",       # Python / Shell comments
    r"^\s*//.*$",      # JS / Java / C++ comments
    r"/\*.*\*/",       # Block comments
]


def clean_structure(structure_text: str) -> str:
    """
    Clean a project structure string by removing irrelevant entries.
    
    Filters out:
    - Configuration files
    - Build artifacts
    - Hidden directories
    - Documentation files
    - Dependency directories
    
    Args:
        structure_text: Raw project structure string
        
    Returns:
        Cleaned structure string with only relevant entries
    """
    if not structure_text:
        logger.warning("Empty structure text provided to cleaner")
        return ""
    
    cleaned_lines = []
    removed_count = 0
    
    for line in structure_text.splitlines():
        raw = line.strip().lower()
        
        # Skip empty lines
        if not raw:
            continue
        
        # Skip comments
        if any(re.search(pattern, raw) for pattern in COMMENT_PATTERNS):
            removed_count += 1
            continue
        
        # Skip forbidden keywords
        if any(word in raw for word in FORBIDDEN_KEYWORDS):
            removed_count += 1
            continue
        
        # Skip forbidden files
        if any(raw.endswith(f.lower()) for f in FORBIDDEN_FILES):
            removed_count += 1
            continue
        
        # Skip forbidden extensions
        if any(raw.endswith(ext) for ext in FORBIDDEN_EXTENSIONS):
            removed_count += 1
            continue
        
        # Skip forbidden directories
        if any(f"/{d}/" in raw or raw == f"{d}/" or raw.endswith(f"/{d}") for d in FORBIDDEN_DIRS):
            removed_count += 1
            continue
        
        cleaned_lines.append(line)
    
    logger.info(f"Structure cleaning complete: removed {removed_count} entries")
    return "\n".join(cleaned_lines)


def is_relevant_file(filename: str) -> bool:
    """
    Check if a file is relevant for test generation.
    
    Args:
        filename: Name of the file to check
        
    Returns:
        True if the file should be considered for test generation
    """
    filename_lower = filename.lower()
    
    # Check forbidden files
    if filename_lower in {f.lower() for f in FORBIDDEN_FILES}:
        return False
    
    # Check forbidden extensions
    for ext in FORBIDDEN_EXTENSIONS:
        if filename_lower.endswith(ext):
            return False
    
    # Check forbidden keywords
    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in filename_lower:
            return False
    
    return True
