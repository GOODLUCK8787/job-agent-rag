# Job Agent RAG

<div align="center">

**面向大学生的 AI 求职助手**

*基于 FastAPI + LangChain + ChromaDB + DeepSeek 大模型*

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 项目简介

Job Agent RAG 是一个面向大学生的智能求职助手，专为寻找实习和校招岗位的同学设计。它结合了 **RAG（检索增强生成）** 与 **多 Skill Agent 系统**，提供从简历评估到模拟面试的全流程求职支持。

**核心能力：**

- 上传个人文档（PDF/TXT），构建专属知识库
- 基于向量语义搜索，从知识库中精准检索信息
- 岗位 JD 与简历的智能匹配分析，输出结构化改进报告
- 多轮 AI 模拟技术面试，支持追问和实时评分
- SSE（Server-Sent Events）流式输出，像 ChatGPT 一样逐字显示
- 完全可配置的大模型 API 设置，支持任意兼容提供商

> **适合谁？** 正在准备实习/校招面试的计算机及相关专业大学生，以及想了解 RAG + AI Agent 实战开发的初学者。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **Web 框架** | FastAPI 0.115 + Uvicorn | 高性能异步 Python Web 框架 |
| **前端** | 原生 HTML/CSS/JS | ChatGPT 风格暗色主题，SSE 流式接收 |
| **大模型 (LLM)** | DeepSeek | 兼容 OpenAI SDK，可替换为任意提供商 |
| **嵌入模型 (Embedding)** | SiliconFlow BAAI/bge-m3 | 1024 维中文友好向量，自研适配器 |
| **向量数据库** | ChromaDB 1.5.9 | 持久化磁盘存储，开箱即用 |
| **文档处理** | pypdf | PDF 文本提取 |
| **文本切分** | RecursiveCharacterTextSplitter | 中文感知的智能分块 |
| **流式传输** | SSE (Server-Sent Events) | 单向实时数据推送 |

### 核心概念速览

这里用通俗的语言解释项目中用到的几个关键技术概念，帮助 AI Agent 初学者快速理解：

**RAG（Retrieval-Augmented Generation，检索增强生成）**

大模型的知识是训练时固定的，不知道你的个人简历里写了什么。RAG 的思路是：先把你的文档切成小块，转成向量存起来；提问时，先从向量库里搜出最相关的片段，再把"问题 + 搜到的资料"一起喂给大模型，让它基于真实资料回答。这样就避免了模型"一本正经地胡说八道"（幻觉问题）。

**Embedding（嵌入 / 向量化）**

计算机不认识"精通 Python"这几个汉字，但它认识数字。Embedding 就是用一个模型把一段文字转换成一串数字（向量），比如 1024 个浮点数。语义相似的文字，它们的向量在数学空间里也相近。这样就能用余弦相似度来"搜索意思相近的内容"，而不是搜索关键词。

**ChromaDB（向量数据库）**

专门存储和检索向量的数据库。你可以把它理解为"语义版搜索引擎"——你输入一个问题，它不搜关键词，而是搜哪些文档片段在语义上最接近你的问题。本项目使用 ChromaDB 的持久化模式，数据保存在 `vectorstore/` 目录下，重启不丢失。

**Skill（技能模块）**

Skill 是本项目的核心设计模式。简单说，一个 Skill 就是一个独立的功能模块，内部通过精心设计的 Prompt（提示词）调用大模型，外部通过 FastAPI 路由暴露接口。它不是框架，不引入额外依赖——就是"一个 Python 文件 + 一个函数"。这种设计让你可以随时加新功能，而不用改任何现有代码。

**Agent Workflow（智能体工作流）**

普通的 AI 对话是"一轮一问一答"。Agent 则是有状态、多步骤的工作流——它能记住之前说过什么，根据上下文决定下一步做什么。比如模拟面试 Agent：它会根据你上一轮的回答质量，决定是追问深挖、切换话题，还是结束面试。这种"感知-决策-执行"的循环，就是 Agent 的核心。

**State 管理（状态管理）**

Agent 需要"记性"。本项目的面试 Agent 用 Python 字典 `_sessions` 在内存中管理会话状态，记录当前轮次、历史问答、每轮评分等。这是一个教学友好的简化实现——生产环境建议换成 Redis 或 PostgreSQL。

**Streaming（流式输出）**

传统做法是等大模型生成完整个回答再一次性返回，用户要等好几秒。流式输出则是模型每生成一个词（token），就立刻推送到浏览器，像 ChatGPT 那样逐字打印。这极大提升了使用体验。技术上用 SSE（Server-Sent Events）实现，是一种 HTTP 原生的单向推送协议——比 WebSocket 更简单，在 AI 场景下完全够用。

## 项目架构

```
┌─────────────────────────────────────────────────────────┐
│                     浏览器 (Web UI)                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │ AI 对话  │ │ 知识库   │ │ 岗位匹配 │ │  模拟面试  │ │
│  │(流式输出)│ │  上传    │ │  分析    │ │  (Agent)   │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────┬─────┘ │
│       │             │            │               │       │
│       └─────────────┴────────────┴───────────────┘       │
│                        │ SSE / JSON                       │
└────────────────────────┼─────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────┐
│                   FastAPI 服务端                           │
│  ┌─────────────────────┴──────────────────────────────┐  │
│  │                  路由层 (main.py)                   │  │
│  │  /chat  /chat-stream  /search  /rag-chat-stream   │  │
│  │  /upload  /analyze-jd  /interview/*   /health      │  │
│  └──┬──────────┬──────────┬──────────┬───────────────┘  │
│     │          │          │          │                    │
│  ┌──▼──┐  ┌───▼───┐  ┌───▼───┐  ┌───▼──────────────┐  │
│  │ LLM │  │ Skill │  │  RAG   │  │  面试 Agent      │  │
│  │服务 │  │  系统 │  │  服务  │  │  (有状态)        │  │
│  └──┬──┘  └───┬───┘  └──┬────┘  └───┬──────────────┘  │
│     │         │          │           │                    │
│     │    ┌────▼────┐     │           │                    │
│     │    │岗位匹配 │     │           │                    │
│     │    │  Skill  │     │           │                    │
│     │    └─────────┘     │           │                    │
│     │                    │           │                    │
└─────┼────────────────────┼───────────┼────────────────────┘
      │                    │           │
      ▼                    ▼           ▼
┌──────────┐    ┌──────────────┐  ┌──────────┐
│ DeepSeek │    │   ChromaDB    │  │  会话    │
│   大模型  │    │  (向量数据库)  │  │  内存    │
└──────────┘    └──────┬───────┘  └──────────┘
                       │
                  ┌────▼────┐
                  │SiliconFlow│
                  │  嵌入模型 │
                  └──────────┘
```

## RAG 工作流程

整个 RAG 分两阶段：**入库**（文档→向量）和**问答**（问题→回答）。

```
📥 入库阶段
  1. 上传文档 ────────► 2. 文本切块 ────────► 3. 向量化
     (.pdf/.txt)         (每块 800 字)        (BAAI/bge-m3, 1024维)
                                                       │
                                                       ▼
                                              4. 存入 ChromaDB
                                                 持久化到 disk

📤 问答阶段
  5. 用户提问 ────────► 6. 语义检索 ────────► 7. 生成回答
     (同样做向量化)       Top-K 最相似片段        LLM + 参考资料
                                                       │
                                                       ▼
                                              8. 流式推送到浏览器
                                                 (SSE 逐 token 推送)
```

**入库阶段详解：**

1. **上传**：用户上传 PDF 或 TXT 文件，服务端用 `pypdf` 提取原始文本
2. **切块**：用 `RecursiveCharacterTextSplitter` 把长文本切成 800 字左右的小块（chunk），块与块之间有 100 字重叠，避免关键信息被切断在边界。分隔符考虑了中文标点（`。！？；，`）
3. **向量化**：每个文本块通过 `BAAI/bge-m3` 嵌入模型转换成一个 1024 维的向量
4. **存储**：向量 + 原始文本 + 元数据（来源文件名、chunk 编号）一起存入 ChromaDB

**问答阶段详解：**

5. **提问向量化**：用户的问题同样经过嵌入模型，变成一个 1024 维向量
6. **语义检索**：在 ChromaDB 中做余弦相似度搜索，找出 Top-K（默认 3）个最相关的文档片段
7. **生成回答**：把检索到的片段作为"参考资料"拼入 System Prompt，让大模型基于这些真实资料回答问题
8. **流式推送**：答案通过 SSE 逐 token 推送到浏览器，实现打字机效果

> **为什么用 RAG 而不是直接让模型回答？** 因为大模型不知道你的简历内容，也不知道你上传的 JD 文档。如果直接问它"我的简历匹配这个岗位吗"，它只能猜测或编造。RAG 让它真正"看到"你的资料后再回答。

## Skill 系统

Skill 是本项目的**核心设计模式**。每个 Skill 是一个独立的 Python 模块，内部通过 Prompt Engineering（提示词工程）调用大模型，外部通过 FastAPI 路由暴露功能。

| Skill | 模块文件 | 功能描述 |
|-------|---------|---------|
| **岗位匹配分析** | `app/services/skills/jd_match_skill.py` | 四维评分系统（技术栈 25 + 项目经验 25 + 岗位职责 25 + 工程能力 25），输出结构化分析报告，包含优势、缺口、改进建议、学习路线 |
| **模拟面试** | `app/services/skills/interview_skill.py` | 多轮有状态 Agent，内存会话管理，动态追问生成，逐题评分，最终总结 |

**设计模式：**

```
Skill 函数（Prompt Engineering）
    └── 调用 LLM 服务（OpenAI SDK）
        └── 通过 FastAPI Route 暴露
```

**如何新增一个 Skill？**

1. 在 `app/services/skills/` 下创建一个新 Python 文件
2. 写一个函数，接收输入，用 Prompt 调用 LLM，返回结构化结果
3. 在 `main.py` 中添加一个路由，调用这个函数

零框架锁定，零额外依赖。这正是 Skill 设计的美妙之处——你不需要学任何新概念就能扩展项目。

## Agent Workflow（面试 Agent）

模拟面试是本项目第一个**有状态的 Agent**，它展示了从"一问一答"到"多轮决策"的完整升级路径：

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐
│  开始    │────►│ 生成第1题    │────►│  等待用户    │
│  面试    │     │ (LLM 调用)   │     │  回答        │
└──────────┘     └──────────────┘     └──────┬───────┘
                                             │
                              ┌──────────────┘
                              ▼
                    ┌──────────────────┐
                    │  分析回答        │
                    │  → 评分 (1-10)   │
                    │  → 反馈 (优点+不足) │
                    │  → 决策 (追问/换题/结束) │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼                             ▼
      ┌────────────┐               ┌──────────────┐
      │ 追问/换题   │               │  结束面试     │
      │ 下一轮     │──────────────►│  生成总结     │
      │            │   等待回答     │  关闭会话     │
      └────────────┘               └──────────────┘
```

**Agent 的核心能力：**

- **上下文记忆**：每轮问答都记入历史，后续追问时带上下文注入 Prompt
- **动态决策**：LLM 根据回答质量决定"追问深挖"还是"换新话题"（同一话题最多追问 2 次）
- **有边界运行**：最多 5 轮，避免无限循环
- **结构化输出**：用 `SCORE: / FEEDBACK: / NEXT:` 格式让 LLM 输出可解析的结构化文本

**State 管理实现：** 内存中的 `_sessions` 字典，以 UUID 作为 key，存储：
- `direction`：面试方向（如"Python 后端开发"）
- `round`：当前轮次
- `history`：完整问答历史列表，每项包含 `{question, answer, score, feedback}`
- `current_question`：当前等待回答的问题
- `finished`：是否已结束

生产环境建议替换为 Redis/PostgreSQL 持久化存储，支持跨重启恢复和多用户并发。

## 项目目录结构

```
job-agent-rag/
├── main.py                          # FastAPI 入口，所有路由定义
├── requirements.txt                 # Python 依赖清单
├── .env                             # API 密钥和配置（不提交 Git）
├── .gitignore
├── README.md                        # 英文文档
├── README_CN.md                     # 中文文档（本文件）
├── CHANGELOG.md                     # 英文更新日志
├── CHANGELOG_CN.md                  # 中文更新日志
├── install.bat                      # Windows 一键安装脚本
├── start.bat                        # Windows 一键启动脚本
│
├── app/
│   ├── __init__.py
│   └── services/
│       ├── __init__.py
│       ├── llm_service.py           # LLM 客户端：普通对话 & 流式输出
│       ├── document_service.py      # 文件上传 & 文本提取（PDF/TXT）
│       ├── rag_service.py           # RAG 核心：嵌入、索引、检索、问答
│       └── skills/
│           ├── __init__.py
│           ├── jd_match_skill.py    # 岗位匹配分析 Skill
│           └── interview_skill.py   # 多轮面试 Agent Skill
│
├── static/
│   ├── css/
│   │   └── style.css               # ChatGPT 风格暗色主题样式
│   └── js/
│       └── app.js                   # 前端逻辑（SSE 流式接收、设置管理）
│
├── templates/
│   └── index.html                   # 单页应用（含 5 个功能标签页）
│
├── uploads/                         # 用户上传的文件（不提交 Git）
└── vectorstore/                     # ChromaDB 向量数据（不提交 Git）
```

## 功能一览

| 标签页 | 功能 | 技术亮点 |
|--------|------|---------|
| **AI 对话** | 通用求职咨询 / 基于知识库的 RAG 问答 | SSE 流式输出、打字机效果 |
| **知识库上传** | 拖拽上传 PDF/TXT，自动入库 | 中文感知分块、向量语义索引 |
| **岗位匹配分析** | 上传 JD + 简历，四维打分 | 结构化 Prompt、校招场景定制 |
| **模拟面试** | 多轮技术面试、追问、评分 | 有状态 Agent、动态决策 |
| **API 设置** | 自定义 API Key / 接口地址 / 模型名 | localStorage 持久化、动态客户端创建 |

## 安装教程

### 环境要求

- Python 3.10+
- Windows / macOS / Linux

### Windows 一键启动

```bat
# 1. 运行安装脚本（创建虚拟环境 + 安装依赖）
install.bat

# 2. 编辑 .env 文件，填入你的 API 密钥
notepad .env

# 3. 启动
start.bat
```

### 手动安装

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置 API 密钥
cp .env.example .env
# 编辑 .env，填入你自己的密钥

# 5. 启动服务
python main.py
```

浏览器打开 **http://127.0.0.1:8000** 即可使用。

## API 配置

项目支持**两层 API 配置**，灵活切换：

### 1. 服务端默认配置（`.env` 文件）

```env
# 大模型（DeepSeek）
DEEPSEEK_API_KEY=sk-your-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# 嵌入模型（SiliconFlow）
EMBEDDING_API_KEY=sk-your-key-here
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_MODEL=BAAI/bge-m3

# 服务器
HOST=127.0.0.1
PORT=8000
```

### 2. 浏览器端覆盖配置（Web UI 设置页）

在 **API 设置** 标签页中，你可以覆盖 API Key、Base URL 和模型名称。这些配置保存在浏览器的 `localStorage` 中，每次请求时自动注入，**优先级高于 `.env`**。

这意味着你可以随时在 DeepSeek、OpenAI 或任何兼容接口之间切换，无需重启服务。

### API 接口一览

| 方法 | 路径 | 功能 |
|------|------|------|
| `GET` | `/` | Web 界面 |
| `GET` | `/health` | 健康检查 |
| `POST` | `/chat` | 普通对话 |
| `POST` | `/chat-stream` | 流式对话（SSE） |
| `POST` | `/search` | 知识库向量搜索 |
| `POST` | `/rag-chat` | 普通 RAG 问答 |
| `POST` | `/rag-chat-stream` | 流式 RAG 问答（SSE） |
| `POST` | `/upload` | 上传文档到知识库 |
| `POST` | `/analyze-jd` | JD-简历匹配分析 |
| `POST` | `/interview/start` | 开始模拟面试 |
| `POST` | `/interview/reply` | 提交面试回答 |

## 启动方法

```bash
# 开发模式（代码修改自动重载）
python main.py

# 自定义端口
# 编辑 .env 中的 PORT=8000 为其他端口

# 生产部署（关闭热重载，需要去掉 reload=True 参数）
# 建议配合 nginx + 进程管理器（如 pm2 或 supervisor）
```

启动后访问：**http://127.0.0.1:8000**

## 后续规划

- [ ] 用户认证与多租户支持（一人一知识库）
- [ ] 持久化面试会话存储（Redis / PostgreSQL）
- [ ] 简历结构化解析（自动提取技能、项目、教育背景）
- [ ] 更多 Skills：求职信生成、薪资谈判模拟、行业知识问答
- [ ] 中英文界面切换（i18n）
- [ ] Docker 镜像与一键云端部署
- [ ] RAG 检索质量评测基准

## 开源协议

MIT License — 详见 [LICENSE](LICENSE) 文件。

---

<div align="center">
用 ❤️ 为每一位进入 IT 行业的大学生而构建
</div>
