# Local Study Copilot

Local Study Copilot is a local-first RAG assistant for personal notes, PDFs, Markdown files, and plain text documents.

It runs on your machine with:

- Python for the application runtime
- FastAPI for the local API
- Ollama for local LLM chat and embeddings
- Semantic Kernel for chat model integration
- Qdrant for vector search

## What It Does

You can index study material from local files and ask questions in a console chat. The assistant retrieves relevant chunks from Qdrant, sends them to a local Ollama model through Semantic Kernel, and answers with source references.

Supported document types:

- `.pdf`
- `.md`
- `.markdown`
- `.txt`

## Quick Start

1. Install dependencies:

```powershell
python -m pip install -e ".[dev]"
```

2. Make sure Ollama and Qdrant are running.

3. Pull the default models if you do not already have them:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

4. Start the app:

```powershell
local-study-copilot
```

The command starts the FastAPI backend and opens a console chat in the same terminal.

## Console Commands

```text
/add C:\path\to\file.pdf
/add C:\path\to\folder
/exit
```

Any other input is treated as a question.

## API

When the app is running, the API is available at:

```text
http://127.0.0.1:8000
```

Useful endpoints:

- `GET /health`
- `POST /documents/path`
- `POST /documents/upload`
- `POST /chat`

Example request:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/documents/path" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"path":"C:\\notes\\study.md"}'
```

## Configuration

Configuration is read from environment variables:

| Variable | Default |
| --- | --- |
| `LOCAL_STUDY_API_HOST` | `127.0.0.1` |
| `LOCAL_STUDY_API_PORT` | `8000` |
| `LOCAL_STUDY_QDRANT_URL` | `http://localhost:6333` |
| `LOCAL_STUDY_COLLECTION` | `local_study_copilot` |
| `LOCAL_STUDY_OLLAMA_HOST` | `http://localhost:11434` |
| `LOCAL_STUDY_CHAT_MODEL` | `llama3.2:3b` |
| `LOCAL_STUDY_EMBEDDING_MODEL` | `nomic-embed-text` |
| `LOCAL_STUDY_CHUNK_SIZE` | `1200` |
| `LOCAL_STUDY_CHUNK_OVERLAP` | `200` |
| `LOCAL_STUDY_TOP_K` | `5` |

## Architecture

The project keeps responsibilities separated:

- `presentation` contains the FastAPI app and console chat
- `application` contains use cases and ports
- `infrastructure` contains Ollama, Semantic Kernel, Qdrant, and file loading adapters
- `domain` contains shared application models

This keeps the core workflows testable without binding them directly to HTTP, the console, Qdrant, or Ollama.

## Development

Run tests:

```powershell
pytest
```

Run a local RAG smoke test against Ollama and Qdrant:

```powershell
python scripts/smoke_test.py
```

Run only the API:

```powershell
local-study-copilot --api-only
```

Run only the console chat:

```powershell
local-study-copilot --chat-only
```
