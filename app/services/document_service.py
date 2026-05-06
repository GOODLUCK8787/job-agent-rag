import os
from pathlib import Path
from fastapi import UploadFile

import pypdf

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


def save_upload(file: UploadFile) -> Path:
    """保存上传文件到 uploads/ 目录，返回保存后的路径"""
    file_path = UPLOAD_DIR / file.filename
    content = file.file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    return file_path


def extract_text(file_path: Path) -> str:
    """根据文件后缀提取文本：支持 .txt 和 .pdf"""
    suffix = file_path.suffix.lower()

    if suffix == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    if suffix == ".pdf":
        reader = pypdf.PdfReader(str(file_path))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n".join(pages)

    raise ValueError(f"不支持的文件格式: {suffix}，目前仅支持 .txt 和 .pdf")


def process_document(file: UploadFile) -> dict:
    """上传文件的完整处理流程：保存 → 提取文本 → 返回预览"""
    file_path = save_upload(file)
    text = extract_text(file_path)
    preview = text[:500]
    return {
        "filename": file.filename,
        "saved_path": str(file_path),
        "total_chars": len(text),
        "preview": preview,
    }
