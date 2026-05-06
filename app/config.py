"""
Centralized configuration for Job Agent RAG.

All environment variable access lives here. Other modules import from config
rather than calling os.getenv() directly.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Server ────────────────────────────────────────────
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# ── LLM (DeepSeek / OpenAI-compatible) ────────────────
LLM_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
LLM_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# ── Embedding (SiliconFlow / OpenAI-compatible) ───────
EMBEDDING_API_KEY = os.getenv("EMBEDDING_API_KEY", "")
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_BASE_URL", "https://api.siliconflow.cn/v1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")

# ── RAG ───────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
UPLOAD_DIR = BASE_DIR / "uploads"
COLLECTION_NAME = "job_agent_docs"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
CHUNK_SEPARATORS = ["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]

# ── Interview Agent ───────────────────────────────────
INTERVIEW_MAX_ROUNDS = 5

# ── LLM Params ────────────────────────────────────────
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 1024
