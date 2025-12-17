"""
Test file policy module.
Determines which files should have tests generated for them.
"""

from pathlib import Path
from typing import Set, Tuple

from src.config import logger


# Keywords indicating non-business code
FORBIDDEN_KEYWORDS: Set[str] = {
    "example",
    "exemple",
    "sample",
    "dummy",
    "mock",
    "fixture",
    "conftest",
}

# Files that should never be tested directly
FORBIDDEN_FILES: Set[str] = {
    "__init__.py",
    "__main__.py",
    "main.py",
    "conf.py",
    "conftest.py",
    
    # Python build/config
    "setup.py",
    "setup.cfg",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    
    # JavaScript/TypeScript config
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "angular.json",
    "vite.config.ts",
    "vite.config.js",
    "webpack.config.js",
    "tsconfig.json",
    "tsconfig.app.json",
    "tsconfig.spec.json",
    "jest.config.js",
    "jest.config.ts",
    
    # Java/Maven/Gradle
    "pom.xml",
    "build.gradle",
    "settings.gradle",
    "gradlew",
    "gradlew.bat",
}

# Extensions that are not executable or testable
FORBIDDEN_EXTENSIONS: Set[str] = {
    ".md", ".txt", ".json", ".yml", ".yaml",
    ".xml", ".env", ".ini", ".properties", ".toml",
    ".lock", ".log", ".pid",
    
    # Assets
    ".html", ".css", ".scss", ".less", ".sass",
    ".svg", ".png", ".jpg", ".jpeg", ".gif", ".ico",
    ".woff", ".woff2", ".ttf", ".eot",
    
    # Data
    ".csv", ".sql", ".db", ".sqlite",
}

# Directories to completely ignore
FORBIDDEN_DIRS: Set[str] = {
    ".git", ".idea", ".vscode", ".cursor",
    "__pycache__", ".venv", "venv", "env", ".env",
    ".mypy_cache", ".pytest_cache", ".tox", ".nox",
    "eggs", ".eggs", "*.egg-info",
    
    # JavaScript
    "node_modules", ".npm",
    
    # Build outputs
    "dist", "build", "target", "out", "bin", "obj",
    ".angular", ".nx", ".next", ".nuxt",
    
    # Test directories (don't test tests)
    "tests", "test", "__tests__", "spec", "specs",
    
    # Documentation
    "docs", "doc", "documentation",
}

# Patterns indicating existing test files
TEST_FILE_PATTERNS: Tuple[str, ...] = (
    ".spec.",
    ".test.",
    "_test.",
    "_spec.",
    "test_",
)

# Supported programming languages
SUPPORTED_EXTENSIONS: Set[str] = {
    ".py",           # Python
    ".java",         # Java
    ".js", ".jsx",   # JavaScript
    ".ts", ".tsx",   # TypeScript
    ".c", ".cpp", ".cc", ".h", ".hpp",  # C/C++
    ".go",           # Go
    ".rs",           # Rust
    ".rb",           # Ruby
    ".php",          # PHP
    ".cs",           # C#
    ".swift",        # Swift
    ".kt", ".kts",   # Kotlin
}


def should_generate_tests(file: Path) -> bool:
    """
    Determine if a file should have tests generated for it.
    
    Applies a series of filters to identify files that:
    - Are source code files
    - Are not already test files
    - Are not configuration files
    - Are in supported languages
    
    Args:
        file: Path to the file to check
        
    Returns:
        True if tests should be generated for this file
    """
    if not file.is_file():
        return False
    
    file_name = file.name.lower()
    suffix = file.suffix.lower()
    
    # 1. Check for forbidden directories in path
    file_parts_lower = {part.lower() for part in file.parts}
    if any(forbidden in file_parts_lower for forbidden in FORBIDDEN_DIRS):
        logger.debug(f"Skipping (forbidden dir): {file}")
        return False
    
    # 2. Check if file is explicitly excluded
    if file_name in {f.lower() for f in FORBIDDEN_FILES}:
        logger.debug(f"Skipping (forbidden file): {file}")
        return False
    
    # 3. Check for forbidden extensions
    if suffix in FORBIDDEN_EXTENSIONS:
        logger.debug(f"Skipping (forbidden extension): {file}")
        return False
    
    # 4. Check if it's already a test file
    if any(pattern in file_name for pattern in TEST_FILE_PATTERNS):
        logger.debug(f"Skipping (already a test file): {file}")
        return False
    
    # 5. Check for forbidden keywords
    if any(keyword in file_name for keyword in FORBIDDEN_KEYWORDS):
        logger.debug(f"Skipping (forbidden keyword): {file}")
        return False
    
    # 6. Check if language is supported
    if suffix not in SUPPORTED_EXTENSIONS:
        logger.debug(f"Skipping (unsupported language): {file}")
        return False
    
    logger.debug(f"Including for test generation: {file}")
    return True


def get_testable_files(base_dir: Path) -> list[Path]:
    """
    Get all files in a directory that should have tests generated.
    
    Args:
        base_dir: Base directory to scan
        
    Returns:
        List of paths to testable files
    """
    testable = []
    
    if not base_dir.exists():
        logger.warning(f"Directory does not exist: {base_dir}")
        return testable
    
    for file in base_dir.rglob("*"):
        if should_generate_tests(file):
            testable.append(file)
    
    logger.info(f"Found {len(testable)} testable files in {base_dir}")
    return testable
