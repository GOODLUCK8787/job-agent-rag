import os
import json
import uvicorn
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from app.services.llm_service import chat as llm_chat, chat_with_system, stream_chat
from app.services.document_service import save_upload, extract_text
from app.services.rag_service import index_document, search as rag_search, answer_with_rag
from app.services.skills.jd_match_skill import analyze_jd_match
from app.services.skills.interview_skill import start_interview, process_answer

app = FastAPI(title="Job Agent RAG", version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# === Pydantic Models ===

class ChatRequest(BaseModel):
    message: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None


class QueryRequest(BaseModel):
    query: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None


class InterviewStartRequest(BaseModel):
    direction: str


class InterviewReplyRequest(BaseModel):
    interview_id: str
    answer: str


# === Pages ===

@app.get("/")
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok"}


# === Chat ===

@app.post("/chat")
def chat_route(req: ChatRequest):
    reply = llm_chat(req.message, api_key=req.api_key, base_url=req.base_url, model=req.model)
    return {"reply": reply}


@app.post("/chat-stream")
def chat_stream(req: ChatRequest):
    """流式聊天：SSE 格式逐 token 推送"""
    def generate():
        try:
            for token in stream_chat(
                req.message, "你是一个求职助手，帮助大学生找工作。",
                api_key=req.api_key, base_url=req.base_url, model=req.model,
            ):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


# === RAG ===

@app.post("/search")
def search_route(req: QueryRequest):
    results = rag_search(req.query, k=3)
    return {"query": req.query, "results": results}


@app.post("/rag-chat")
def rag_chat(req: QueryRequest):
    result = answer_with_rag(req.query, top_k=3)
    return {"query": req.query, "answer": result["answer"], "sources": result["sources"]}


@app.post("/rag-chat-stream")
def rag_chat_stream(req: QueryRequest):
    """RAG 流式问答：先检索，再流式生成回答"""
    result = answer_with_rag(req.query, top_k=3)
    sources = result.get("sources", [])

    def generate():
        try:
            # 先发送 sources
            yield f"data: {json.dumps({'sources': sources})}\n\n"
            # 再流式发送 answer
            chunks = rag_search(req.query, k=3)
            if not chunks:
                yield f"data: {json.dumps({'token': '知识库中没有足够信息。'})}\n\n"
            else:
                from app.services.rag_service import build_rag_prompt
                system_prompt = build_rag_prompt(req.query, chunks)
                for token in stream_chat(
                    req.query, system_prompt,
                    api_key=req.api_key, base_url=req.base_url, model=req.model,
                ):
                    yield f"data: {json.dumps({'token': token})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


# === Upload ===

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    file_path = save_upload(file)
    text = extract_text(file_path)
    chunk_count = index_document(text, file.filename)
    return {
        "filename": file.filename,
        "total_chars": len(text),
        "chunk_count": chunk_count,
        "indexed": True,
    }


# === JD Match ===

@app.post("/analyze-jd")
def analyze_jd(jd_file: UploadFile = File(...), resume_file: UploadFile = File(...)):
    jd_path = save_upload(jd_file)
    resume_path = save_upload(resume_file)
    jd_text = extract_text(jd_path)
    resume_text = extract_text(resume_path)
    analysis = analyze_jd_match(jd_text, resume_text)
    return {
        "jd_filename": jd_file.filename,
        "resume_filename": resume_file.filename,
        "analysis": analysis,
    }


# === Interview ===

@app.post("/interview/start")
def interview_start(req: InterviewStartRequest):
    result = start_interview(req.direction)
    return result


@app.post("/interview/reply")
def interview_reply(req: InterviewReplyRequest):
    result = process_answer(req.interview_id, req.answer)
    return result


# === Main ===

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host=host, port=port, reload=True)
