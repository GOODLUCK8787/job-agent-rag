"""LLM Service — DeepSeek 聊天封装，支持流式输出 + 动态 API 配置"""

import os
from typing import Iterator, Optional

from openai import OpenAI
from openai.types.chat import ChatCompletionChunk

# 默认配置（来自 .env，作为兜底）
DEFAULT_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEFAULT_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEFAULT_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


def _make_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> OpenAI:
    """动态创建 OpenAI 客户端。未传参则回退到 .env 默认值"""
    return OpenAI(
        api_key=api_key or DEFAULT_API_KEY,
        base_url=base_url or DEFAULT_BASE_URL,
    )


# === 普通模式（保留旧接口，调试用） ===

def chat(
    message: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> str:
    """非流式聊天"""
    return chat_with_system(
        message, "你是一个求职助手，帮助大学生找工作。",
        api_key=api_key, base_url=base_url, model=model,
    )


def chat_with_system(
    user_message: str,
    system_prompt: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> str:
    """非流式聊天（带 system prompt）"""
    client = _make_client(api_key, base_url)
    response = client.chat.completions.create(
        model=model or DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
        max_tokens=1024,
        stream=False,
    )
    return response.choices[0].message.content


# === 流式模式 ===

def stream_chat(
    user_message: str,
    system_prompt: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Iterator[str]:
    """流式聊天：逐 token 返回文本块"""
    client = _make_client(api_key, base_url)
    stream = client.chat.completions.create(
        model=model or DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
        max_tokens=1024,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
