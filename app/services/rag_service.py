import os
from pathlib import Path

from openai import OpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

from app.services.llm_service import chat_with_system

VECTORSTORE_DIR = Path(__file__).resolve().parent.parent.parent / "vectorstore"
VECTORSTORE_DIR.mkdir(exist_ok=True)

COLLECTION_NAME = "job_agent_docs"

_embedding_client = None
_vectorstore = None


def _get_embedding_client() -> OpenAI:
    global _embedding_client
    if _embedding_client is None:
        _embedding_client = OpenAI(
            api_key=os.getenv("EMBEDDING_API_KEY", ""),
            base_url=os.getenv("EMBEDDING_BASE_URL", "https://api.siliconflow.cn/v1"),
        )
    return _embedding_client


class _SiliconFlowEmbeddings:
    """自定义 embedding 类，直接调用 SiliconFlow API（绕过 langchain_openai）"""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        client = _get_embedding_client()
        model = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
        resp = client.embeddings.create(model=model, input=texts)
        return [d.embedding for d in resp.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def get_embeddings() -> _SiliconFlowEmbeddings:
    return _SiliconFlowEmbeddings()


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        embeddings = get_embeddings()
        _vectorstore = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(VECTORSTORE_DIR),
        )
    return _vectorstore


def split_text(text: str, chunk_size: int = 800, chunk_overlap: int = 100) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
    )
    chunks = splitter.split_text(text)
    return chunks


def index_document(text: str, filename: str) -> int:
    """切块 → embedding → 存入 Chroma。返回 chunk 数量"""
    chunks = split_text(text)
    if not chunks:
        return 0

    metadatas = [
        {"filename": filename, "chunk_index": i}
        for i in range(len(chunks))
    ]

    vectorstore = get_vectorstore()
    vectorstore.add_texts(chunks, metadatas=metadatas)
    return len(chunks)


def search(query: str, k: int = 3) -> list[dict]:
    """对 query 做 embedding，从 Chroma 检索最相似的 top-k chunk"""
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search(query, k=k)
    return [
        {"content": doc.page_content, "metadata": doc.metadata}
        for doc in docs
    ]


def build_rag_prompt(query: str, chunks: list[dict]) -> str:
    """把检索到的 chunk 拼成 system prompt 中的参考资料"""
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        src = chunk["metadata"].get("filename", "未知")
        ci = chunk["metadata"].get("chunk_index", 0)
        context_parts.append(
            f"[资料 {i}] 来源: {src}, Chunk #{ci}\n{chunk['content']}"
        )
    context = "\n\n".join(context_parts)

    return (
        "你是一个求职知识库助手，帮助大学生找工作。\n\n"
        "请优先依据以下参考资料回答用户的问题。\n"
        "如果资料中没有足够信息，请明确说\"知识库中没有足够信息\"，不要编造内容。\n"
        "回答要具体、实用，适合大学生求职场景。\n"
        "最后请列出参考来源（文件名）。\n\n"
        f"参考资料：\n{context}"
    )


def answer_with_rag(query: str, top_k: int = 3) -> dict:
    """RAG 问答：检索 → 拼接 context → 调 LLM 生成回答"""
    chunks = search(query, k=top_k)

    if not chunks:
        return {
            "answer": "知识库中没有足够信息，无法回答该问题。",
            "sources": [],
        }

    system_prompt = build_rag_prompt(query, chunks)
    answer = chat_with_system(query, system_prompt)

    sources = [
        {
            "filename": c["metadata"].get("filename", "未知"),
            "chunk_index": c["metadata"].get("chunk_index", 0),
        }
        for c in chunks
    ]

    return {"answer": answer, "sources": sources}
