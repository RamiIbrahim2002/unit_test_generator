"""
Git repository operations module.
Handles cloning, validation, and cleanup of Git repositories.
"""

import os
import shutil
import stat
import subprocess
from pathlib import Path
from typing import Optional

from src.config import get_settings, logger


class GitOperationError(Exception):
    """Custom exception for Git operation failures."""
    pass


def is_git_url_valid(repo_url: str) -> bool:
    """
    Validate if a URL points to a valid Git repository.
    
    Args:
        repo_url: URL of the Git repository to validate
        
    Returns:
        True if the URL is a valid Git repository, False otherwise
    """
    if not repo_url or not isinstance(repo_url, str):
        logger.warning("Invalid repo_url provided: empty or not a string")
        return False
    
    repo_url = repo_url.strip()
    
    # Basic URL format validation
    if not any(host in repo_url.lower() for host in ["github.com", "gitlab.com", "bitbucket.org"]):
        if not repo_url.endswith(".git") and not repo_url.startswith(("http://", "https://", "git@")):
            logger.warning(f"URL doesn't match expected Git URL patterns: {repo_url}")
            return False
    
    settings = get_settings()
    
    try:
        logger.info(f"Validating Git URL: {repo_url}")
        result = subprocess.run(
            ["git", "ls-remote", "--exit-code", repo_url],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=settings.git_timeout,
            check=False,
        )
        is_valid = result.returncode == 0
        
        if is_valid:
            logger.info(f"Git URL validated successfully: {repo_url}")
        else:
            logger.warning(f"Git URL validation failed: {repo_url}, stderr: {result.stderr.decode()}")
            
        return is_valid
        
    except subprocess.TimeoutExpired:
        logger.error(f"Git URL validation timed out after {settings.git_timeout}s: {repo_url}")
        return False
    except subprocess.SubprocessError as e:
        logger.error(f"Git subprocess error during validation: {e}")
        return False
    except Exception as e:
        logger.exception(f"Unexpected error validating Git URL: {e}")
        return False


def clone_repo(repo_url: str, target_dir: Optional[str] = None) -> Path:
    """
    Clone a Git repository to the local filesystem.
    
    Args:
        repo_url: URL of the Git repository to clone
        target_dir: Optional target directory (defaults to settings.repo_clone_dir)
        
    Returns:
        Path to the cloned repository
        
    Raises:
        GitOperationError: If cloning fails
    """
    settings = get_settings()
    clone_dir = Path(target_dir or settings.repo_clone_dir)
    
    # Clean up existing directory if it exists
    if clone_dir.exists():
        logger.info(f"Removing existing directory: {clone_dir}")
        delete_repo(clone_dir)
    
    try:
        logger.info(f"Cloning repository: {repo_url} -> {clone_dir}")
        
        result = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, str(clone_dir)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=settings.git_timeout * 2,  # Allow more time for cloning
            check=False,
        )
        
        if result.returncode != 0:
            error_msg = result.stderr.decode().strip()
            logger.error(f"Git clone failed: {error_msg}")
            raise GitOperationError(f"Failed to clone repository: {error_msg}")
        
        logger.info(f"Repository cloned successfully to: {clone_dir}")
        return clone_dir
        
    except subprocess.TimeoutExpired:
        logger.error(f"Git clone timed out for: {repo_url}")
        raise GitOperationError("Repository clone timed out. The repository may be too large or slow to respond.")
    except subprocess.SubprocessError as e:
        logger.error(f"Git subprocess error during clone: {e}")
        raise GitOperationError(f"Git operation failed: {e}")


def delete_repo(repo_dir: Optional[Path] = None) -> None:
    """
    Delete the cloned repository directory and all its contents.
    Handles read-only files (common with .git directories on Windows).
    
    Args:
        repo_dir: Optional path to delete (defaults to settings.repo_clone_dir)
    """
    settings = get_settings()
    target_dir = repo_dir or Path(settings.repo_clone_dir)
    
    def remove_readonly(func, path, excinfo):
        """Error handler for shutil.rmtree to handle read-only files."""
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except Exception as e:
            logger.warning(f"Could not remove file {path}: {e}")
    
    if target_dir.exists():
        try:
            logger.info(f"Deleting repository directory: {target_dir}")
            shutil.rmtree(target_dir, onerror=remove_readonly)
            logger.info("Repository directory deleted successfully")
        except Exception as e:
            logger.error(f"Failed to delete repository directory: {e}")
            # Don't raise - cleanup failure shouldn't break the flow


def get_repo_info(repo_dir: Optional[Path] = None) -> dict:
    """
    Get information about the cloned repository.
    
    Args:
        repo_dir: Optional path to the repository
        
    Returns:
        Dictionary with repository information
    """
    settings = get_settings()
    target_dir = repo_dir or Path(settings.repo_clone_dir)
    
    if not target_dir.exists():
        return {"exists": False}
    
    file_count = sum(1 for _ in target_dir.rglob("*") if _.is_file())
    dir_count = sum(1 for _ in target_dir.rglob("*") if _.is_dir())
    
    return {
        "exists": True,
        "path": str(target_dir.absolute()),
        "file_count": file_count,
        "directory_count": dir_count,
    }
