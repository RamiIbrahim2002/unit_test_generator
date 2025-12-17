# Unit Test Generator 🧪

[![Demo Video](https://img.shields.io/badge/Watch-Demo-blue?style=for-the-badge&logo=loom)](https://www.loom.com/share/41e177076aa94a95902f8f85c36027f2)

An intelligent AI agent that analyzes Git repository structures and automatically generates comprehensive unit tests using OpenAI's LLM. Features a modern, cyberpunk-inspired web interface with real-time streaming responses.

## 🎥 Demo

Watch the full demonstration:

<div>
  <a href="https://www.loom.com/share/41e177076aa94a95902f8f85c36027f2">
    <img style="max-width:300px;" src="https://cdn.loom.com/sessions/thumbnails/41e177076aa94a95902f8f85c36027f2-with-play.gif">
  </a>
</div>

## ✨ Features

- 🔍 **Smart Repository Analysis**: Automatically clone and analyze any public Git repository
- 🧠 **AI-Powered Test Planning**: Generates intelligent, structured test organization plans
- 🌐 **Multi-Language Support**: Python, JavaScript/TypeScript, Java, C/C++, Go, Rust, Ruby, PHP, C#, Swift, and Kotlin
- ⚡ **Real-time Streaming**: Watch tests being generated in real-time with Server-Sent Events (SSE)
- 🎨 **Modern UI**: Cyberpunk-inspired dark theme with neon accents and smooth animations
- 🔒 **Security-First**: Input validation, CORS protection, and secure coding practices
- 📊 **Project Statistics**: File count, lines of code, and structure analysis
- 🧹 **Smart Filtering**: Automatically excludes irrelevant files (node_modules, build artifacts, etc.)

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Git installed on your system
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository:**
   ```bash
   git clone git@github.com:RamiIbrahim2002/unit_test_generator.git
   cd unit_test_generator
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   
   # Windows PowerShell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   
   # Windows CMD
   python -m venv venv
   .\venv\Scripts\activate.bat
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
### Running the Application

Start the FastAPI server:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- **Web Interface**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs`
- **Alternative API Docs**: `http://localhost:8000/redoc`
   Then edit `.env` and add your OpenAI API key:
   ```bash
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

### Using the Web Interface

1. Open `http://localhost:8000` in your browser
2. Enter a public GitHub repository URL (e.g., `https://github.com/username/repository`)
3. Click "Generate Tests" and watch the AI analyze and generate tests in real-time

### API Usage Examples

```bash
# Health check
curl http://localhost:8000/health

# Get API info
curl http://localhost:8000/api/info

# Generate tests for a repository (streaming response)
curl "http://localhost:8000/generate-tests?url_repo=https://github.com/pallets/flask"
```📖 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve the web interface |
## 🛠️ Project Structure

```
unit_test_generator/
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── env.example                      # Environment variables template
├── .gitignore                       # Git ignore rules
├── src/
│   ├── __init__.py                 # Package initialization
│   ├── config.py                   # Configuration & settings management
│   ├── github_loader.py            # Git operations (clone, validate, cleanup)
│   ├── project_structure.py        # Project structure analysis
│   ├── structure_cleaner.py        # Filter irrelevant files
│   ├── test_file_police.py         # Determine testable files
│   ├── generate_plan.py            # Test plan generation via LLM
│   ├── generate_unit_tests.py      # Unit test generation via LLM
│   └── generate_tests_by_file.py   # Orchestrate test generation
└── static/
    ├── index.html                   # Web interface
    ├── css/
    │   └── styles.css              # Cyberpunk-inspired styles
    └── js/
        └── chat.js                  # Frontend JavaScript with SSE handling
```

### Architecture Overview

1. **FastAPI Backend**: Handles HTTP requests and streaming responses
2. **LangChain Integration**: Manages LLM interactions with OpenAI
3. **Git Operations**: Clones and analyzes repositories
4. **Test Generation Pipeline**:
   - Repository cloning and validation
   - Project structure analysis
   - Smart file filtering
   - Test plan generation
   - File-by-file test creation
5. **Frontend**: Real-time SSE streaming with modern UI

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

## 🐛 Troubleshooting

### Common Issues

**OpenAI API Key Error**
```bash
# Make sure your .env file has the correct key
OPENAI_API_KEY=sk-your-actual-key
```

**Port Already in Use**
```bash
# Use a different port
uvicorn main:app --reload --port 8001
```

**Git Clone Timeout**
```bash
# Increase timeout in .env
GIT_TIMEOUT=60
```

**Module Not Found**
```bash
# Ensure virtual environment is activated and dependencies installed
source venv/bin/activate  # or .\venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

This project is for educational purposes as part of the TD2 Unit Test Generator assignment.

## 👤 Author

**Rami Ibrahim**  
Ing3Info3 - TD2 Unit Test Generator

---

<div align="center">
  
[![GitHub](https://img.shields.io/badge/GitHub-RamiIbrahim2002-181717?style=flat&logo=github)](https://github.com/RamiIbrahim2002)

Made with ❤️ using FastAPI, LangChain, and OpenAI

</div>
