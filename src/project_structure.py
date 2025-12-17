"""
Project structure analysis module.
Generates a tree representation of a project's file structure.
"""

from pathlib import Path
from typing import Optional

from src.config import get_settings, logger


def get_project_structure(
    base_dir: Optional[str] = None,
    max_depth: int = 10,
    max_files: int = 500,
) -> str:
    """
    Generate a tree representation of the project structure.
    
    Args:
        base_dir: Base directory to analyze (defaults to repo clone dir)
        max_depth: Maximum directory depth to traverse
        max_files: Maximum number of files to include
        
    Returns:
        String representation of the project structure
        
    Example:
        repo/
            src/
                main.py
            tests/
                test_main.py
    """
    settings = get_settings()
    base_path = Path(base_dir or settings.repo_clone_dir)
    
    if not base_path.exists():
        logger.warning(f"Directory does not exist: {base_path}")
        return "Structure du projet :\n(Répertoire vide ou inexistant)"
    
    logger.info(f"Analyzing project structure: {base_path}")
    
    lines = ["Structure du projet :\n"]
    file_count = 0
    
    try:
        # Get all paths and sort them for consistent output
        paths = sorted(base_path.rglob("*"))
        
        for path in paths:
            # Check limits
            if file_count >= max_files:
                lines.append(f"\n... (tronqué après {max_files} fichiers)")
                break
            
            # Calculate depth
            relative = path.relative_to(base_path)
            depth = len(relative.parts)
            
            if depth > max_depth:
                continue
            
            # Build indentation
            indent = "    " * depth
            
            # Format entry
            if path.is_dir():
                lines.append(f"{indent}{path.name}/")
            else:
                lines.append(f"{indent}{path.name}")
                file_count += 1
                
    except Exception as e:
        logger.error(f"Error analyzing project structure: {e}")
        lines.append(f"\n(Erreur lors de l'analyse: {e})")
    
    structure = "\n".join(lines)
    logger.info(f"Project structure analysis complete: {file_count} files found")
    
    return structure


def get_file_stats(base_dir: Optional[str] = None) -> dict:
    """
    Get statistics about files in the project.
    
    Args:
        base_dir: Base directory to analyze
        
    Returns:
        Dictionary with file statistics by extension
    """
    settings = get_settings()
    base_path = Path(base_dir or settings.repo_clone_dir)
    
    stats = {
        "total_files": 0,
        "total_directories": 0,
        "by_extension": {},
    }
    
    if not base_path.exists():
        return stats
    
    for path in base_path.rglob("*"):
        if path.is_file():
            stats["total_files"] += 1
            ext = path.suffix.lower() or "(no extension)"
            stats["by_extension"][ext] = stats["by_extension"].get(ext, 0) + 1
        elif path.is_dir():
            stats["total_directories"] += 1
    
    return stats
