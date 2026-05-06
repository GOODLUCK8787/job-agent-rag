# Job Agent RAG

<div align="center">

**AI-Powered Job Seeking Assistant for College Students**

*Built with FastAPI + LangChain + ChromaDB + DeepSeek LLM*

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## Overview

Job Agent RAG is an intelligent career assistant designed for college students seeking internships and entry-level positions. It combines **Retrieval-Augmented Generation (RAG)** with a **multi-skill agent system** to deliver personalized job-seeking support:

- Build a personal knowledge base from uploaded documents (PDF/TXT)
- Retrieve relevant information via vector semantic search
- Analyze job-resume match scores with structured, actionable feedback
- Conduct multi-round AI-powered mock technical interviews
- Streaming output for real-time response display
- Fully configurable LLM API settings

| Page | Screenshot |
|------|-----------|
| AI Chat (streaming) | *(screenshot placeholder)* |
| Knowledge Base Upload | *(screenshot placeholder)* |
| JD-Resume Match Analysis | *(screenshot placeholder)* |
| Mock Interview | *(screenshot placeholder)* |
| API Settings | *(screenshot placeholder)* |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Web Framework** | FastAPI 0.115 + Uvicorn |
| **Frontend** | Vanilla HTML/CSS/JS (ChatGPT-style dark theme, SSE streaming) |
| **LLM** | DeepSeek (OpenAI-compatible SDK, configurable to any provider) |
| **Embedding** | SiliconFlow BAAI/bge-m3 (custom embedding adapter) |
| **Vector Store** | ChromaDB 1.5.9 (persistent, on-disk storage) |
| **Document Processing** | pypdf (PDF parsing), RecursiveCharacterTextSplitter (chunking) |
| **Streaming** | Server-Sent Events (SSE) |

---

## Project Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Browser (UI)                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │  AI Chat │ │  Upload  │ │ JD Match │ │  Interview  │ │
│  │(streaming)│ │          │ │          │ │  (Agent)    │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────┬─────┘ │
│       │             │            │               │       │
│       └─────────────┴────────────┴───────────────┘       │
│                        │ SSE / JSON                       │
└────────────────────────┼─────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────┐
│                   FastAPI Server                          │
│  ┌─────────────────────┴──────────────────────────────┐  │
│  │                  Route Layer (main.py)              │  │
│  │  /chat  /chat-stream  /search  /rag-chat-stream   │  │
│  │  /upload  /analyze-jd  /interview/*   /health      │  │
│  └──┬──────────┬──────────┬──────────┬───────────────┘  │
│     │          │          │          │                    │
│  ┌──▼──┐  ┌───▼───┐  ┌───▼───┐  ┌───▼──────────────┐  │
│  │ LLM │  │ Skill │  │  RAG   │  │ Interview Agent  │  │
│  │Svc  │  │System │  │Service │  │  (Stateful)      │  │
│  └──┬──┘  └───┬───┘  └──┬────┘  └───┬──────────────┘  │
│     │         │          │           │                    │
│     │    ┌────▼────┐     │           │                    │
│     │    │JD Match │     │           │                    │
│     │    │  Skill  │     │           │                    │
│     │    └─────────┘     │           │                    │
│     │                    │           │                    │
└─────┼────────────────────┼───────────┼────────────────────┘
      │                    │           │
      ▼                    ▼           ▼
┌──────────┐    ┌──────────────┐  ┌──────────┐
│ DeepSeek │    │  ChromaDB     │  │ Session  │
│   LLM    │    │ (VectorStore) │  │  Memory  │
└──────────┘    └──────┬───────┘  └──────────┘
                       │
                  ┌────▼────┐
                  │SiliconFlow│
                  │Embedding │
                  └──────────┘
```

---

## RAG Workflow

```
1. UPLOAD                  2. CHUNK                   3. EMBED
   Document ────────►   Text Chunks ────────►   Vector Embeddings
   (.pdf/.txt)        (800 chars each)         (BAAI/bge-m3, 1024d)
                                                       │
                                                       ▼
                                               4. STORE (ChromaDB)
                                                  Persist to disk

5. QUERY                  6. RETRIEVE               7. GENERATE
   User Input ────────►   Top-K Similar Chunks ──►   LLM Answer
   (embedd query)         (similarity_search)        (with context)
                                                       │
                                                       ▼
                                               8. STREAM to Browser
                                                  (SSE tokens)
```

---

## Skill System

Skills are independent, self-contained modules that encapsulate domain-specific logic. Each skill internally calls the LLM service with a structured prompt, and exposes its functionality through a FastAPI route.

| Skill | Module | Description |
|-------|--------|-------------|
| **JD Match** | `app/services/skills/jd_match_skill.py` | 4-dimension scoring (Tech Stack 25 + Project Experience 25 + Job Responsibility 25 + Engineering Capability 25), outputs structured analysis with strengths, gaps, improvement suggestions, and learning roadmap |
| **Mock Interview** | `app/services/skills/interview_skill.py` | Multi-turn stateful agent with in-memory session management, dynamic follow-up generation, per-answer scoring, and final summary |

**Design Pattern:**

```
Skill Function (prompt engineering)
    └── calls LLM Service (OpenAI SDK)
        └── exposed via FastAPI Route
```

Each skill is a pure prompt-engineering unit — no framework lock-in, easy to extend. To add a new skill, create a file under `app/services/skills/` with a function that takes inputs and returns structured output, then wire it to a route in `main.py`.

---

## Agent Workflow (Interview)

The mock interview is the project's first **stateful Agent**:

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐
│  START   │────►│ Generate Q1  │────►│ Wait for      │
│Interview │     │ (LLM call)   │     │ User Answer   │
└──────────┘     └──────────────┘     └──────┬───────┘
                                             │
                              ┌──────────────┘
                              ▼
                    ┌──────────────────┐
                    │ Analyze Answer   │
                    │ Score + Feedback │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼                             ▼
      ┌────────────┐               ┌──────────────┐
      │ Follow-up  │               │ DONE          │
      │ Question   │──────────────►│ Generate      │
      │ (next turn)│   Wait for    │ Summary       │
      └────────────┘   Answer      │ End Session   │
                                   └──────────────┘
```

**State Management:** In-memory `_sessions` dict with `round`, `history`, `current_question`, `finished` flag. Each turn appends `{question, answer, score, feedback}` to history, enabling context-aware follow-ups without external session storage.

---

## Project Structure

```
job-agent-rag/
├── main.py                          # FastAPI entry point, all routes
├── requirements.txt                 # Python dependencies
├── .env                             # API keys & config (git-ignored)
├── .gitignore
├── README.md
├── CHANGELOG.md
├── install.bat                      # Windows: one-click setup
├── start.bat                        # Windows: one-click launch
│
├── app/
│   ├── __init__.py
│   └── services/
│       ├── __init__.py
│       ├── llm_service.py           # LLM client: chat, stream_chat
│       ├── document_service.py      # File upload & text extraction
│       ├── rag_service.py           # Embedding, indexing, retrieval, RAG Q&A
│       └── skills/
│           ├── __init__.py
│           ├── jd_match_skill.py    # JD-Resume match analysis skill
│           └── interview_skill.py   # Multi-turn interview agent skill
│
├── static/
│   ├── css/
│   │   └── style.css               # ChatGPT-style dark theme
│   └── js/
│       └── app.js                   # Frontend logic (SSE streaming, settings)
│
├── templates/
│   └── index.html                   # Single-page app (5 tabs)
│
├── uploads/                         # Uploaded files (git-ignored)
└── vectorstore/                     # ChromaDB persisted data (git-ignored)
```

---

## Installation

### Prerequisites

- Python 3.10+
- Windows / macOS / Linux

### Quick Start (Windows)

```bat
# 1. Run the install script
install.bat

# 2. Edit .env and add your API keys
notepad .env

# 3. Launch
start.bat
```

### Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys
cp .env.example .env
# Edit .env with your own keys

# 5. Start server
python main.py
```

Open http://127.0.0.1:8000 in your browser.

---

## API Configuration

The project supports **two layers** of API configuration:

### 1. Server-Side Defaults (`.env`)

```env
# LLM (DeepSeek)
DEEPSEEK_API_KEY=sk-your-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# Embedding (SiliconFlow)
EMBEDDING_API_KEY=sk-your-key-here
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_MODEL=BAAI/bge-m3

# Server
HOST=127.0.0.1
PORT=8000
```

### 2. Client-Side Overrides (Browser Settings)

The **Settings** page in the UI allows users to override API key, base URL, and model name — stored in `localStorage` and injected into every API request. These take precedence over `.env` defaults.

Supported providers: DeepSeek, OpenAI, or any OpenAI-compatible API endpoint.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Web UI |
| `GET` | `/health` | Health check |
| `POST` | `/chat` | Non-streaming chat |
| `POST` | `/chat-stream` | Streaming chat (SSE) |
| `POST` | `/search` | Vector search only |
| `POST` | `/rag-chat` | Non-streaming RAG Q&A |
| `POST` | `/rag-chat-stream` | Streaming RAG Q&A (SSE) |
| `POST` | `/upload` | Upload document to knowledge base |
| `POST` | `/analyze-jd` | JD-Resume match analysis |
| `POST` | `/interview/start` | Start mock interview |
| `POST` | `/interview/reply` | Submit interview answer |

---

## Roadmap

- [ ] User authentication & multi-tenancy
- [ ] Persistent interview session storage (Redis/PostgreSQL)
- [ ] Resume parsing & structured extraction
- [ ] More skills: cover letter generation, salary negotiation coach
- [ ] i18n support (English / Chinese toggle)
- [ ] Docker & one-click cloud deployment
- [ ] Evaluation benchmark for RAG retrieval quality

---

## License

MIT License — see [LICENSE](LICENSE) file for details.

---

<div align="center">
Made with ❤️ for college students entering the tech industry
</div>
