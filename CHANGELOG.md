# Changelog

All notable changes to the Job Agent RAG project.

---

## v0.9.0 — Streaming & Custom API Settings (2026-05-07)

**Phase 9: AI Product Experience Upgrade**

### Added
- SSE streaming chat endpoints (`/chat-stream`, `/rag-chat-stream`)
- `stream_chat()` generator in LLM service with per-token yield
- Frontend streaming consumption via `fetch()` + `ReadableStream` with typewriter effect
- Custom API configuration page (API Key, Base URL, Model) persisted in `localStorage`
- Dynamic API client factory `_make_client()` supporting on-the-fly provider switching
- Optional `api_key`/`base_url`/`model` fields in all request Pydantic models
- Settings page UI with save/clear functionality and toast notifications
- SVG icons replacing emoji throughout the UI

### Changed
- Chat mode buttons now trigger streaming by default
- `llm_service.py` fully rewritten for streaming-first architecture
- `main.py` refactored with SSE `StreamingResponse` endpoints
- HTML/CSS/JS all updated for professional SaaS product appearance

### Technical
- SSE format: `data: {json}\n\n` with `data: [DONE]\n\n` terminator
- RAG streaming: sends sources first, then streams answer tokens
- Client-side config injection via `injectApiConfig()` helper

---

## v0.8.0 — Web UI (2026-05-07)

**Phase 8: ChatGPT-Style Frontend**

### Added
- Single-page web application with 4 functional tabs
- ChatGPT-inspired dark theme CSS (~550 lines)
- AI Chat page with mode toggle (Standard / RAG Knowledge Base)
- Knowledge Base Upload page with drag-and-drop support
- JD-Resume Match Analysis page
- Mock Interview page with multi-turn chat UI
- Sidebar navigation with active state tracking
- Jinja2 template rendering with `Jinja2Templates`
- Static file serving via `StaticFiles`

### Technical
- Vanilla JavaScript with `fetch()` API, no framework dependencies
- `markdownToHtml()` renderer for LLM output (bold, headings, bullets)
- Responsive design with mobile breakpoint (768px)
- Custom scrollbar styling, loading spinners, fade-in animations

---

## v0.7.0 — Interview Agent (2026-05-07)

**Phase 7: Multi-Turn Interview Simulator**

### Added
- Stateful interview agent with in-memory session management (`_sessions` dict)
- `start_interview(direction)` — generates first question based on target role
- `process_answer(interview_id, answer)` — analyzes answer, scores, decides next action
- Dynamic follow-up question generation (max 2 per topic, up to 5 rounds)
- Interview summary generation on completion
- LLM output parsing for structured fields (SCORE/FEEDBACK/NEXT)

### Technical
- Session model: `{direction, round, history[], current_question, finished}`
- History context builder for LLM prompt injection
- Per-round scoring with average calculation in summary
- UUID-based interview ID generation

---

## v0.6.0 — JD Match Skill (2026-05-07)

**Phase 6: JD-Resume Match Analysis**

### Added
- Structured 4-dimension scoring system (100 points total):
  - Tech Stack Match (25 pts)
  - Project Experience Match (25 pts)
  - Job Responsibility Match (25 pts)
  - Engineering Capability Match (25 pts)
- Analysis output template: overall score, strengths, skill gaps, improvement suggestions, learning roadmap
- Multi-file upload endpoint accepting both JD and resume files
- Detailed prompt engineering for campus recruitment context

### Technical
- Standalone skill module pattern with `SYSTEM_PROMPT` template
- Uses `chat_with_system()` — skill is pure prompt engineering, no extra dependencies

---

## v0.5.0 — RAG Q&A (2026-05-07)

**Phase 5: RAG Query & Answer**

### Added
- `answer_with_rag(query, top_k)` — end-to-end RAG pipeline
- `build_rag_prompt(query, chunks)` — assembles system prompt with retrieved context
- `/rag-chat` and `/search` API endpoints
- Source attribution in RAG responses (filename + chunk index)
- Empty result handling with fallback message

### Technical
- Retrieval → Context Assembly → LLM Generation pipeline
- Chinese-aware chunk separators in `RecursiveCharacterTextSplitter`
- Context window management via top-k limiting

---

## v0.4.0 — RAG Core (2026-05-07)

**Phase 4: Embedding & Vector Storage**

### Added
- Custom `_SiliconFlowEmbeddings` class (direct OpenAI SDK calls, bypassing langchain_openai)
- `get_embeddings()` — embedding client factory with connection pooling
- `split_text()` — RecursiveCharacterTextSplitter with Chinese-aware separators
- `index_document()` — chunk → embed → store pipeline
- `search()` — semantic similarity search with top-k retrieval
- ChromaDB persistent storage at `vectorstore/`

### Fixed
- **Critical:** langchain_openai `OpenAIEmbeddings` produced incorrect similarity scores (frontend document scored lower than backend for frontend queries). Replaced with custom `_SiliconFlowEmbeddings` class using raw `openai.OpenAI` client. Required clearing and rebuilding the vector store.

### Technical
- Embedding model: SiliconFlow `BAAI/bge-m3` (1024-dimensional)
- ChromaDB 1.5.9 (pinned for Windows pre-built wheel compatibility)
- Chunk config: 800 chars, 100 overlap

---

## v0.3.0 — Document Upload (2026-05-07)

**Phase 3: File Upload & Text Extraction**

### Added
- `save_upload(file)` — multipart file upload handler
- `extract_text(file_path)` — supports PDF (pypdf) and TXT (UTF-8)
- `/upload` endpoint with file validation
- `UPLOAD_DIR` auto-creation on startup

### Technical
- FastAPI `UploadFile` + `python-multipart` for form data parsing
- PDF text extraction via `pypdf.PdfReader`
- File extension validation with clear error messages

---

## v0.2.0 — LLM Chat (2026-05-07)

**Phase 2: DeepSeek Chat Integration**

### Added
- OpenAI-compatible client for DeepSeek LLM
- `chat()` — simple conversation endpoint
- `chat_with_system()` — system prompt support
- `/chat` POST endpoint with JSON request/response
- Environment variable configuration via `.env`

### Technical
- `openai` SDK 1.68.2 configured with DeepSeek base URL
- Model: `deepseek-chat`
- Temperature: 0.7, max_tokens: 1024

---

## v0.1.0 — Project Skeleton (2026-05-07)

**Phase 1: FastAPI Foundation**

### Added
- FastAPI application with `uvicorn` server
- Virtual environment setup
- `requirements.txt` with core dependencies
- `.env` configuration file
- `.gitignore` for venv, cache, and sensitive files
- `/` root route with health check
- Project directory structure (`app/services/`, `app/services/skills/`)

### Technical
- FastAPI 0.115.6
- Uvicorn with `reload=True` for development

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.115.6 | Web framework |
| uvicorn | 0.34.0 | ASGI server |
| python-dotenv | 1.0.1 | Environment config |
| openai | 1.68.2 | LLM & embedding API client |
| pypdf | 5.6.0 | PDF text extraction |
| python-multipart | 0.0.20 | File upload parsing |
| langchain | 0.3.22 | Text splitting |
| langchain-community | 0.3.20 | Chroma integration |
| langchain-openai | 0.3.13 | LangChain-OpenAI bridge |
| chromadb | 1.5.9 | Vector database |
