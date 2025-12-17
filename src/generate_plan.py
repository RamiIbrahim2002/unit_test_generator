"""
Test plan generation module.
Uses LLM to generate a structured test plan based on project structure.
"""

from typing import Iterator

from langchain_openai import ChatOpenAI

from src.config import logger


# System prompt for the test planning assistant
SYSTEM_PROMPT = """Tu es un expert en organisation de projets et en tests unitaires.
Tu analyses la structure des projets et proposes une organisation optimale pour les tests.
Tes réponses sont concises, pratiques et suivent les meilleures pratiques de l'industrie."""


def stream_structure(llm: ChatOpenAI, structure: str) -> Iterator[str]:
    """
    Generate a test structure plan based on the project structure.
    
    Streams the LLM response for real-time display.
    
    Args:
        llm: Configured ChatOpenAI instance
        structure: Cleaned project structure string
        
    Yields:
        Chunks of the LLM response as they are generated
    """
    if not structure or not structure.strip():
        logger.warning("Empty structure provided for plan generation")
        yield "⚠️ Structure du projet vide ou non analysable.\n"
        return
    
    prompt = f"""Voici la structure actuelle du projet :

{structure}

En te basant sur cette structure, propose une organisation pour les tests unitaires.

**Instructions :**
1. Retourne uniquement la **nouvelle structure du dossier 'tests/'**
2. Utilise une hiérarchie miroir de la structure source
3. Indique le framework de test recommandé selon le langage détecté
4. Ajoute des commentaires brefs pour les fichiers de configuration nécessaires

**Format de sortie :**
```
tests/
    ├── conftest.py           # Configuration pytest
    ├── test_module1.py       # Tests pour module1
    └── ...
```"""

    logger.info("Generating test structure plan...")
    
    try:
        chunk_count = 0
        for chunk in llm.stream(prompt):
            if chunk.content:
                chunk_count += 1
                yield chunk.content
        
        logger.info(f"Test plan generation complete: {chunk_count} chunks streamed")
        
    except Exception as e:
        logger.error(f"Error during test plan generation: {e}")
        yield f"\n\n❌ Erreur lors de la génération du plan: {e}"


def generate_full_plan(llm: ChatOpenAI, structure: str) -> str:
    """
    Generate a complete test plan (non-streaming version).
    
    Args:
        llm: Configured ChatOpenAI instance
        structure: Cleaned project structure string
        
    Returns:
        Complete test plan as a string
    """
    chunks = list(stream_structure(llm, structure))
    return "".join(chunks)
