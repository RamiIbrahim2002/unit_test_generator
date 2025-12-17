"""
Agent-AI FastAPI Application
Analyzes Git repositories and generates unit tests using LLM.

This is the main entry point for the application.
"""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, HttpUrl

from langchain_openai import ChatOpenAI

from src.config import get_settings, logger
from src.github_loader import clone_repo, delete_repo, is_git_url_valid, GitOperationError
from src.generate_tests_by_file import generate_tests_by_file
from src.generate_plan import stream_structure
from src.project_structure import get_project_structure, get_file_stats
from src.structure_cleaner import clean_structure


# =============================================================================
# Lifespan & Application Setup
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events."""
    # Startup
    logger.info("🚀 Agent-AI starting up...")
    settings = get_settings()
    logger.info(f"Using OpenAI model: {settings.openai_model}")
    
    # Cleanup any leftover repo directory
    delete_repo()
    
    yield
    
    # Shutdown
    logger.info("👋 Agent-AI shutting down...")
    delete_repo()


app = FastAPI(
    title="Agent-AI",
    description="Automatic unit test generation from Git repositories using LLM",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS with security in mind
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# =============================================================================
# Request/Response Models
# =============================================================================

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = "healthy"
    message: str = "API is operational"
    version: str = "1.0.0"


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: str
    detail: str
    code: str


class TestGenerationRequest(BaseModel):
    """Request model for test generation."""
    url_repo: str = Field(..., description="Git repository URL to analyze")


# =============================================================================
# Exception Handlers
# =============================================================================

@app.exception_handler(GitOperationError)
async def git_operation_exception_handler(request: Request, exc: GitOperationError):
    """Handle Git operation errors."""
    logger.error(f"Git operation error: {exc}")
    return JSONResponse(
        status_code=400,
        content={"error": "Git Error", "detail": str(exc), "code": "GIT_ERROR"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors."""
    logger.exception(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred. Please try again.",
            "code": "INTERNAL_ERROR",
        },
    )


# =============================================================================
# Utility Functions
# =============================================================================

def get_llm() -> ChatOpenAI:
    """
    Create a configured ChatOpenAI instance.
    
    Returns:
        Configured LLM instance for streaming
    """
    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_model,
        streaming=True,
        temperature=settings.openai_temperature,
        api_key=settings.openai_api_key,
    )


def validate_git_url(url: str) -> str:
    """
    Validate and sanitize a Git URL.
    
    Args:
        url: The URL to validate
        
    Returns:
        Sanitized URL
        
    Raises:
        HTTPException: If URL is invalid
    """
    if not url or not isinstance(url, str):
        raise HTTPException(
            status_code=400,
            detail="Repository URL is required",
        )
    
    url = url.strip()
    
    # Basic length check to prevent abuse
    if len(url) > 500:
        raise HTTPException(
            status_code=400,
            detail="URL is too long",
        )
    
    # Security: Prevent command injection
    dangerous_chars = [";", "|", "&", "$", "`", "\n", "\r"]
    if any(char in url for char in dangerous_chars):
        raise HTTPException(
            status_code=400,
            detail="Invalid characters in URL",
        )
    
    if not is_git_url_valid(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid Git URL. Please provide a valid repository URL.",
        )
    
    return url


# =============================================================================
# API Routes
# =============================================================================

@app.get("/", include_in_schema=False)
def serve_index():
    """Serve the frontend application."""
    return FileResponse("static/index.html")


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Check API health status.
    
    Returns basic health information about the API.
    """
    return HealthResponse()


@app.get("/api/info", tags=["System"])
async def api_info():
    """
    Get API configuration information.
    
    Returns non-sensitive configuration details.
    """
    settings = get_settings()
    return {
        "version": "1.0.0",
        "model": settings.openai_model,
        "max_git_timeout": settings.git_timeout,
    }


@app.get("/generate-tests", tags=["Test Generation"])
async def generate_tests_endpoint(
    url_repo: str = Query(
        ...,
        description="Git repository URL to analyze",
        min_length=10,
        max_length=500,
        examples=["https://github.com/user/repo"]
    )
):
    """
    Generate unit tests for a Git repository.
    
    This endpoint:
    1. Clones the provided Git repository
    2. Analyzes the project structure
    3. Generates a test plan
    4. Creates unit tests for each eligible file
    
    The response is streamed in real-time as tests are generated.
    
    Args:
        url_repo: The Git repository URL to analyze
        
    Returns:
        StreamingResponse with generated tests in text/plain format
    """
    # Validate URL
    url = validate_git_url(url_repo)
    logger.info(f"Starting test generation for: {url}")
    
    # Get LLM instance
    llm = get_llm()
    
    async def generate() -> AsyncIterator[str]:
        """Async generator for streaming response."""
        try:
            # Clone repository
            yield "📥 Clonage du dépôt en cours...\n\n"
            await asyncio.to_thread(clone_repo, url)
            yield "✅ Dépôt cloné avec succès!\n\n"
            
            # Get and analyze structure
            yield "📊 Analyse de la structure du projet...\n\n"
            structure = get_project_structure()
            structure_cleaned = clean_structure(structure)
            
            # Get file statistics
            stats = get_file_stats()
            yield f"📁 {stats['total_files']} fichiers trouvés\n\n"
            
            # Generate test plan
            yield "## 📋 Plan de tests recommandé\n\n"
            for chunk in stream_structure(llm, structure_cleaned):
                yield chunk
            
            yield "\n\n---\n\n"
            
            # Generate tests for each file
            yield "## 🧪 Tests unitaires générés\n\n"
            
            ai_response = {}
            generate_tests_by_file(llm, ai_response)
            
            files = ai_response.get("files", [])
            if not files:
                yield "⚠️ Aucun fichier éligible pour la génération de tests.\n"
            else:
                for i, file in enumerate(files, 1):
                    yield f"\n\n### 📄 Tests pour `{file['path']}` ({i}/{len(files)})\n\n"
                    for chunk in file.get("code", []):
                        yield chunk
            
            yield "\n\n---\n\n"
            yield "✅ Génération des tests terminée!\n"
            
        except GitOperationError as e:
            logger.error(f"Git error during generation: {e}")
            yield f"\n\n❌ Erreur Git: {e}\n"
        except Exception as e:
            logger.exception(f"Error during test generation: {e}")
            yield f"\n\n❌ Erreur: {e}\n"
        finally:
            # Always cleanup
            await asyncio.to_thread(delete_repo)
    
    return StreamingResponse(
        generate(),
        media_type="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "X-Content-Type-Options": "nosniff",
        },
    )


# =============================================================================
# Development Server
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )
