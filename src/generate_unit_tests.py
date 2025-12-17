"""
Unit test generation module.
Uses LLM to generate unit tests for source code files.
"""

from typing import Iterator

from langchain_openai import ChatOpenAI

from src.config import logger


# System prompt for the test generation assistant
SYSTEM_PROMPT = """Tu es un expert en tests unitaires avec une connaissance approfondie de:
- pytest (Python)
- Jest (JavaScript/TypeScript)
- JUnit (Java)
- autres frameworks de test selon le langage

Tu génères des tests complets, lisibles et maintenables."""


def stream_test(llm: ChatOpenAI, code: str) -> Iterator[str]:
    """
    Generate unit tests for the provided source code.
    
    Streams the LLM response for real-time display.
    
    Args:
        llm: Configured ChatOpenAI instance
        code: Source code to generate tests for
        
    Yields:
        Chunks of the generated test code
    """
    if not code or not code.strip():
        logger.warning("Empty code provided for test generation")
        yield "# Aucun code à tester\n"
        return
    
    # Truncate very long files
    max_code_length = 8000
    if len(code) > max_code_length:
        code = code[:max_code_length] + "\n\n# ... (code tronqué pour limiter la taille)"
        logger.info(f"Code truncated from {len(code)} to {max_code_length} characters")
    
    prompt = f"""Génère des tests unitaires pour le code ci-dessous.

**Instructions :**
1. Utilise le framework de test approprié selon le langage (pytest pour Python, Jest pour JS/TS, JUnit pour Java)
2. Couvre les cas normaux et les cas limites (edge cases)
3. Utilise des noms de tests descriptifs
4. Ajoute des docstrings/commentaires pour expliquer chaque test
5. Termine par une explication de 1-2 phrases résumant les tests

**Format de sortie :**
- Le code des tests en premier (dans un bloc de code)
- L'explication à la fin

**CODE SOURCE :**
```
{code}
```"""

    logger.info("Generating unit tests...")
    
    try:
        chunk_count = 0
        for chunk in llm.stream(prompt):
            if chunk.content:
                chunk_count += 1
                yield chunk.content
        
        logger.info(f"Unit test generation complete: {chunk_count} chunks streamed")
        
    except Exception as e:
        logger.error(f"Error during unit test generation: {e}")
        yield f"\n\n❌ Erreur lors de la génération des tests: {e}"


def generate_full_tests(llm: ChatOpenAI, code: str) -> str:
    """
    Generate complete unit tests (non-streaming version).
    
    Args:
        llm: Configured ChatOpenAI instance
        code: Source code to generate tests for
        
    Returns:
        Complete test code as a string
    """
    chunks = list(stream_test(llm, code))
    return "".join(chunks)


def detect_language(code: str, filename: str = "") -> str:
    """
    Detect the programming language of the provided code.
    
    Args:
        code: Source code content
        filename: Optional filename for extension-based detection
        
    Returns:
        Detected language name
    """
    # Extension-based detection
    ext_map = {
        ".py": "python",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".java": "java",
        ".c": "c",
        ".cpp": "cpp",
        ".go": "go",
        ".rs": "rust",
        ".rb": "ruby",
    }
    
    if filename:
        for ext, lang in ext_map.items():
            if filename.lower().endswith(ext):
                return lang
    
    # Content-based heuristics
    if "def " in code and "import " in code:
        return "python"
    if "function " in code or "const " in code or "=>" in code:
        return "javascript"
    if "public class " in code or "private " in code:
        return "java"
    
    return "unknown"
