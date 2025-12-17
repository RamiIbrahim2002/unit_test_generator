"""
File-by-file test generation orchestrator.
Iterates through project files and generates tests for each eligible file.
"""

from pathlib import Path
from typing import Iterator

from langchain_openai import ChatOpenAI

from src.config import get_settings, logger
from src.generate_unit_tests import stream_test
from src.test_file_police import should_generate_tests


def generate_tests_by_file(
    llm: ChatOpenAI,
    ai_response: dict,
    max_files: int = 50,
) -> int:
    """
    Generate tests for all eligible files in the repository.
    
    Args:
        llm: Configured ChatOpenAI instance
        ai_response: Dictionary to populate with generated tests
        max_files: Maximum number of files to process
        
    Returns:
        Number of files processed
    """
    settings = get_settings()
    repo_path = Path(settings.repo_clone_dir)
    
    ai_response.setdefault("files", [])
    processed_count = 0
    skipped_count = 0
    
    if not repo_path.exists():
        logger.error(f"Repository directory does not exist: {repo_path}")
        return 0
    
    logger.info(f"Starting test generation for repository: {repo_path}")
    
    for file in repo_path.rglob("*"):
        if not file.is_file():
            continue
        
        if processed_count >= max_files:
            logger.warning(f"Reached maximum file limit ({max_files}). Stopping.")
            break
        
        if not should_generate_tests(file):
            skipped_count += 1
            continue
        
        try:
            # Read file content with encoding fallback
            code = read_file_safely(file)
            if not code:
                logger.warning(f"Empty or unreadable file: {file}")
                continue
            
            relative_path = file.relative_to(repo_path)
            logger.info(f"Generating tests for: {relative_path}")
            
            ai_response["files"].append({
                "path": relative_path.as_posix(),
                "code": stream_test(llm, code),
                "language": file.suffix.lstrip("."),
            })
            
            processed_count += 1
            
        except Exception as e:
            logger.error(f"Error processing file {file}: {e}")
            continue
    
    logger.info(
        f"Test generation complete: {processed_count} files processed, "
        f"{skipped_count} files skipped"
    )
    
    return processed_count


def read_file_safely(file_path: Path, max_size: int = 100_000) -> str:
    """
    Read a file with proper encoding handling and size limits.
    
    Args:
        file_path: Path to the file to read
        max_size: Maximum file size in bytes to read
        
    Returns:
        File content as string, or empty string on failure
    """
    try:
        # Check file size first
        if file_path.stat().st_size > max_size:
            logger.warning(f"File too large, skipping: {file_path}")
            return ""
        
        # Try UTF-8 first, then fall back to latin-1
        encodings = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
        
        for encoding in encodings:
            try:
                return file_path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue
        
        # Last resort: read with error replacement
        return file_path.read_text(encoding="utf-8", errors="replace")
        
    except Exception as e:
        logger.error(f"Failed to read file {file_path}: {e}")
        return ""


def get_files_summary(ai_response: dict) -> dict:
    """
    Get a summary of the generated tests.
    
    Args:
        ai_response: Dictionary containing generated tests
        
    Returns:
        Summary statistics
    """
    files = ai_response.get("files", [])
    
    languages = {}
    for file in files:
        lang = file.get("language", "unknown")
        languages[lang] = languages.get(lang, 0) + 1
    
    return {
        "total_files": len(files),
        "by_language": languages,
    }
