# RamiIbrahim_Ing3Info3_td2_unit_test_generator 🧪

An intelligent agent that analyzes Git repository structures and automatically generates unit tests using OpenAI's LLM. Features a modern, cyberpunk-inspired web interface with real-time streaming responses.

## ✨ Features

- **Git Repository Analysis**: Clone and analyze any public Git repository
- **Intelligent Test Planning**: Generates a structured test organization plan
- **Multi-Language Support**: Supports Python, JavaScript/TypeScript, Java, C/C++, Go, Rust, Ruby, PHP, C#, Swift, and Kotlin
- **Real-time Streaming**: Watch tests being generated in real-time
- **Modern UI**: Dark theme with neon accents and smooth animations
- **Security-First**: Input validation, CORS protection, and secure coding practices

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Git
- OpenAI API key

### Installation

1. Clone or navigate to the project directory:
   ```bash
   cd agent-ai
   ```

2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   .\venv\Scripts\Activate.ps1  # Windows PowerShell
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp env.example .env
   # Edit .env and add your OpenAI API key
   ```

### Running the Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at `http://localhost:8000`

## 📖 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve the web interface |
| `/health` | GET | Health check endpoint |
| `/api/info` | GET | API configuration info |
| `/generate-tests?url_repo=<URL>` | GET | Generate tests for a repository (streaming) |

### Example Usage

```bash
# Health check
curl http://localhost:8000/health

# Generate tests for a repository
curl "http://localhost:8000/generate-tests?url_repo=https://github.com/user/repo"
```

## 🛠️ Project Structure

```
agent-ai/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── env.example            # Environment variables template
├── src/
│   ├── __init__.py        # Package initialization
│   ├── config.py          # Configuration & settings management
│   ├── github_loader.py   # Git operations (clone, validate, cleanup)
│   ├── project_structure.py # Project structure analysis
│   ├── structure_cleaner.py # Filter irrelevant files
│   ├── test_file_police.py # Determine testable files
│   ├── generate_plan.py   # Test plan generation via LLM
│   ├── generate_unit_tests.py # Unit test generation via LLM
│   └── generate_tests_by_file.py # Orchestrate test generation
└── static/
    ├── index.html         # Web interface
    ├── css/styles.css     # Modern dark theme styles
    └── js/chat.js         # Frontend JavaScript
```

## ⚙️ Configuration

All configuration is done via environment variables. See `env.example` for available options:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `OPENAI_MODEL` | No | gpt-4o-mini | OpenAI model to use |
| `OPENAI_TEMPERATURE` | No | 0.7 | Model temperature (0.0-2.0) |
| `HOST` | No | 0.0.0.0 | Server host |
| `PORT` | No | 8000 | Server port |
| `GIT_TIMEOUT` | No | 30 | Git operation timeout (seconds) |

### LangSmith Tracing (Optional)

For monitoring and debugging LLM calls:

```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your-langsmith-api-key
```

## 🔒 Security Features

- **Input Validation**: All user inputs are validated and sanitized
- **URL Validation**: Git URLs are verified before cloning
- **CORS Protection**: Configurable allowed origins
- **Command Injection Prevention**: Dangerous characters are blocked
- **Automatic Cleanup**: Cloned repositories are deleted after processing

## 🎨 UI Features

- **Cyberpunk Aesthetic**: Dark theme with electric cyan and magenta accents
- **Real-time Streaming**: Watch AI responses appear character by character
- **Code Highlighting**: Syntax-aware code block rendering
- **Responsive Design**: Works on desktop and mobile devices
- **Smooth Animations**: Fade-in effects and micro-interactions

## 📝 Best Practices Implemented

Following the LangChain.js coding standards:

- ✅ Modular code organization with clear separation of concerns
- ✅ Comprehensive type hints and documentation
- ✅ Robust error handling with custom exceptions
- ✅ Configuration management with Pydantic Settings
- ✅ Structured logging throughout the application
- ✅ Input validation and sanitization
- ✅ Async patterns for non-blocking operations
- ✅ Pinned dependency versions for reproducibility

## 🧪 Supported Languages

The test generator supports the following programming languages:

- Python (pytest)
- JavaScript/TypeScript (Jest)
- Java (JUnit)
- C/C++
- Go
- Rust
- Ruby
- PHP
- C#
- Swift
- Kotlin

## 📄 License

This project is for educational purposes as part of the TD2 Unit Test Generator assignment.

## 👤 Author

Rami Ibrahim - Ing3Info3 TD2
