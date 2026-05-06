# 更新日志

Job Agent RAG 项目所有重要变更记录。

---

## v0.9.0 — 流式输出 + 自定义 API 设置 (2026-05-07)

**第九阶段：AI 产品体验升级**

### 新增功能
- SSE（Server-Sent Events）流式对话接口 `/chat-stream` 和 `/rag-chat-stream`
- `stream_chat()` 生成器函数，逐 token 返回大模型输出
- 前端通过 `fetch()` + `ReadableStream` 实现打字机流式效果
- 自定义 API 配置页面（API Key、Base URL、Model），配置保存到 `localStorage`
- 动态 API 客户端工厂函数 `_make_client()`，支持运行时切换 API 提供商
- 所有请求模型（Pydantic）新增可选的 `api_key`/`base_url`/`model` 字段
- API 设置页 UI：保存/清除/Toast 提示
- 全局图标从 Emoji 升级为 SVG 矢量图标

### 架构变化
- `llm_service.py` 全面重写为"流式优先"架构，`stream_chat()` 为核心函数
- `main.py` 新增 `StreamingResponse` 端点，使用 `media_type="text/event-stream"`
- 前端 JS 从 `JSON response` 模式重构为 `SSE event-driven` 模式

### 技术点
- SSE 数据格式：`data: {json}\n\n`，以 `data: [DONE]\n\n` 作为流结束标记
- RAG 流式问答设计：先发送检索来源（sources），再流式发送答案
- 客户端配置注入：`injectApiConfig()` 工具函数，在每次请求时合并 localStorage 中的设置

### 遇到的问题
- **SSE 调试困难**：浏览器 Network 面板中 SSE 请求不会自动显示响应体，需要切到 EventStream 子标签查看
- **token 截断**：部分中文字符在多字节编码时可能出现半个 token，前端做字符级拼接即可规避

### 踩坑记录
- SSE 响应头 `Content-Type: text/event-stream` 不能省略，否则浏览器不会触发 `ReadableStream`
- 流式生成器中的异常必须内部 catch 并转为 SSE error 事件，否则前端收不到任何错误信息（连接直接中断）
- `StreamingResponse` 的 generator 必须用 `def`（同步生成器），不能用 `async def`，因为 `openai` SDK 的流式迭代是同步的

---

## v0.8.0 — Web 界面 (2026-05-07)

**第八阶段：ChatGPT 风格前端**

### 新增功能
- 单页 Web 应用，包含 4 个功能标签页 + 设置页
- ChatGPT 风格的暗色主题 CSS（约 550 行）
- AI 对话页：支持标准模式 / RAG 知识库模式切换
- 知识库上传页：支持拖拽上传文件
- 岗位匹配分析页：上传 JD 和简历，查看分析报告
- 模拟面试页：多轮对话式面试界面
- 侧边栏导航，带活跃状态高亮
- Jinja2 模板渲染 + StaticFiles 静态文件服务

### 架构变化
- 新增 `templates/` 和 `static/` 目录，从纯 API 服务升级为全栈 Web 应用
- `main.py` 挂载 `StaticFiles` 和 `Jinja2Templates`

### 技术点
- 纯原生 JavaScript，零前端框架依赖，上手门槛降到最低
- `markdownToHtml()` 渲染器：支持标题、粗体、列表
- 响应式布局：768px 断点适配移动端
- 自定义滚动条、加载动画、消息淡入效果

### 遇到的问题
- **Jinja2 的 `{{ }}` 与 Vue/React 模板语法冲突**：好在项目没用前端框架，避开了这个问题
- **SSE 与普通请求混用**：对话页默认走流式接口，需要在前端区分 SSE 和 JSON 两种响应处理逻辑

### 踩坑记录
- FastAPI 中 `StaticFiles` 必须 mount 在 `Jinja2Templates` 之前，否则静态资源路由会被模板拦截
- 前端 Markdown 渲染不要用 `innerHTML` 直接插入未过滤的 LLM 输出，本项目仅做简单正则替换，生产环境应使用 DOMPurify 等 XSS 防护库

---

## v0.7.0 — 面试 Agent (2026-05-07)

**第七阶段：多轮模拟面试**

### 新增功能
- 有状态面试 Agent，内存字典 `_sessions` 管理所有会话
- `start_interview(direction)`：根据目标岗位方向生成第一道面试题
- `process_answer(interview_id, answer)`：分析回答 → 评分 → 决定下一步动作
- 动态追问：回答浅则深挖同一话题，回答好则切换新话题（同一话题最多追问 2 次）
- 面试结束自动生成总结性评价（总评 + 亮点 + 待提升 + 学习建议）
- LLM 结构化输出解析：`SCORE:` / `FEEDBACK:` / `NEXT:` 字段

### 架构变化
- Skill 系统从"纯函数"升级为"有状态 Agent"，引入会话生命周期管理
- UUID 短 ID（8 位）作为面试会话标识

### 技术点
- 面试会话模型：`{direction, round, history[], current_question, finished}`
- 历史上下文构建器：`_build_history_text()` 将结构化历史转成 LLM 可理解的纯文本
- 逐轮评分求平均，生成面试总结

### 遇到的问题
- **LLM 输出格式不稳定**：偶尔 LLM 不遵循 `SCORE:/FEEDBACK:/NEXT:` 格式，解析失败时默认给 5 分
- **追问策略调参**：追问太少显得不够深入，追问太多又显得刁难。最终定为"同一话题最多 2 次追问，总共不超过 5 轮"

### 踩坑记录
- LLM 输出的结构化文本解析，一定要加 `try/except` 兜底。实际测试中发现 LLM 偶尔会在 `SCORE:` 后面写 "7-8/10" 这种区间分数，导致 `int()` 解析失败
- 内存存储意味着服务重启后所有面试会话消失。对于教学项目可以接受，但生产环境必须换持久化方案

---

## v0.6.0 — 岗位匹配 Skill (2026-05-07)

**第六阶段：JD-简历匹配分析**

### 新增功能
- 四维结构化评分体系（满分 100）：
  - 技术栈匹配度（25 分）
  - 项目经验匹配度（25 分）
  - 岗位职责匹配度（25 分）
  - 工程能力匹配度（25 分）
- 分析报告输出模板：综合评分、匹配优势、技能缺口、改进建议、推荐学习方向
- 双文件上传接口：同时接收 JD 文件和简历文件
- 面向校招场景的详细 Prompt Engineering

### 架构变化
- 建立 Skill 模块标准范式：`SYSTEM_PROMPT` 模板 + 单一导出函数
- Skill 内部通过 `chat_with_system()` 调用 LLM，纯 Prompt Engineering，零额外依赖

### 技术点
- Prompt 设计要点：严格评分（不注水）、具体建议（到技术栈名称）、校招语境
- 评分校准：大学生实习岗位平均匹配度在 40-60 分区间，Prompt 中明确告知 LLM

### 遇到的问题
- **评分虚高**：初始版本没有在 Prompt 中说明基准分，LLM 动辄给到 80+。加入"大学生实习岗位平均匹配度 40-60 分"的提示后，评分趋于合理
- **简历信息缺失判定**：Prompt 中增加了"简历中没有提到就按缺失处理，不要猜测"，避免 LLM 自行脑补

### 踩坑记录
- Skill 模式的关键优势：每个 Skill 独立一个文件，互不干扰。即使某个 Skill 的 Prompt 写崩了，也不影响其他功能
- Prompt 里的 Markdown 标题（###）会干扰某些 LLM 的输出格式解析，但 DeepSeek 处理良好

---

## v0.5.0 — RAG 问答 (2026-05-07)

**第五阶段：RAG 查询与生成**

### 新增功能
- `answer_with_rag(query, top_k)`：端到端 RAG 问答管线
- `build_rag_prompt(query, chunks)`：将检索到的文档片段组装进 System Prompt
- `/rag-chat` 和 `/search` 接口
- RAG 回答中的来源标注（文件名 + chunk 编号）
- 知识库检索为空时的兜底回复

### 架构变化
- `rag_service.py` 新增问答层，从"只查不答"升级为"查 + 答"闭环
- LLM 服务的 `chat_with_system()` 被 RAG 问答复用

### 技术点
- RAG 三阶段管线：检索 → 上下文拼接 → LLM 生成
- `RecursiveCharacterTextSplitter` 使用中文感知的分隔符链：`\n\n → \n → 。 → ！ → ？ → ； → ， → 空格 → 字符级`
- 通过 `top_k` 限制注入 LLM 的上下文长度，避免超出 token 限制

### 遇到的问题
- **检索结果不相关**：早期测试中发现有些检索结果和问题关系不大。排查后发现是嵌入模型的问题（详见 v0.4.0 的踩坑记录）
- **知识库为空时的体验**：直接报错体验差，改为返回友好提示"知识库中没有足够信息"

### 踩坑记录
- RAG Prompt 必须明确告诉 LLM"如果资料中没有就说不清楚，不要编造"，否则 LLM 会忽略参考资料直接凭训练知识回答
- `build_rag_prompt()` 中的 chunk 编号和文件名很重要——回答末尾列出参考来源，用户点击确认增强了可信度

---

## v0.4.0 — RAG 核心 (2026-05-07)

**第四阶段：嵌入与向量存储**

### 新增功能
- 自定义 `_SiliconFlowEmbeddings` 类（直接调用 OpenAI SDK，绕过 langchain_openai）
- `get_embeddings()`：嵌入客户端工厂，带连接池复用
- `split_text()`：中文感知的文本分块器
- `index_document()`：完整的 分块 → 嵌入 → 存储 流水线
- `search()`：语义相似度检索，Top-K 返回
- ChromaDB 持久化存储到 `vectorstore/` 目录

### 架构变化
- 引入向量数据库层（ChromaDB），形成完整 RAG 技术栈
- 自研嵌入适配器替代 langchain_openai 的 `OpenAIEmbeddings`

### 技术点
- 嵌入模型：SiliconFlow `BAAI/bge-m3`（1024 维），中英文双语支持
- ChromaDB 版本锁定 1.5.9（Windows 预编译 wheel 兼容性要求）
- 分块参数：800 字符/块，100 字符重叠

### 遇到的问题与修复
- **严重问题：langchain_openai `OpenAIEmbeddings` 相似度评分异常**

  现象：用前端岗位的 JD 查询，后端岗位的文档却排在了前端岗位的文档前面。语义上完全不相关的内容被判为高相似度。

  根因：langchain_openai 的 `OpenAIEmbeddings` 在处理 SiliconFlow 的嵌入 API 时，底层对返回向量的解析方式有差异，导致向量值出现系统性偏差。

  解决方案：放弃 langchain_openai，直接用原生 `openai.OpenAI` 客户端调用 SiliconFlow 的 embeddings API，封装为自定义 `_SiliconFlowEmbeddings` 类。

  影响：修复后需要删除旧的 `vectorstore/` 目录并重新入库所有文档，因为旧向量数据全部无效。

### 踩坑记录
- ChromaDB 在 Windows 上需要 Visual C++ 运行时，某些版本缺少预编译 wheel 会导致 `pip install` 失败。锁定 `chromadb==1.5.9` 可规避
- 嵌入模型的 API Key 通常和聊天模型的 API Key 是分开的（不同服务商），务必在 `.env` 中分开配置
- 向量维度不匹配是常见的运行时错误——如果换了嵌入模型，必须清空旧向量库重新入库

---

## v0.3.0 — 文档上传 (2026-05-07)

**第三阶段：文件上传与文本提取**

### 新增功能
- `save_upload(file)`：multipart 文件上传处理器
- `extract_text(file_path)`：支持 PDF（pypdf）和 TXT（UTF-8）两种格式
- `/upload` 接口，含文件类型校验
- `uploads/` 目录在服务启动时自动创建

### 技术点
- FastAPI `UploadFile` + `python-multipart` 解析表单数据
- PDF 文本提取通过 `pypdf.PdfReader`，逐页提取再合并
- 文件后缀名校验，不支持的格式返回明确错误信息

### 遇到的问题
- **PDF 提取中文乱码**：部分 PDF 文件使用了非标准字体编码，`extract_text()` 返回空或乱码。目前 pypdf 对中文 PDF 的支持有限，复杂排版的 PDF 可能需要换 PyMuPDF（fitz）等库
- **大文件上传**：FastAPI 默认没有请求体大小限制，但大文件上传应考虑加 `MaximumContentLength` 限制

### 踩坑记录
- PDF 文件上传后务必用二进制模式 `"wb"` 写入，文本模式会损坏 PDF 的二进制结构
- `UploadFile.file.read()` 返回的是 `bytes`，不是 `str`，写入文件时注意区分

---

## v0.2.0 — LLM 对话 (2026-05-07)

**第二阶段：DeepSeek 大模型接入**

### 新增功能
- 基于 OpenAI 兼容 SDK 接入 DeepSeek 大模型
- `chat()`：简单对话接口
- `chat_with_system()`：带 System Prompt 的对话，支持角色设定
- `/chat` POST 接口，JSON 请求/响应
- `.env` 环境变量配置

### 技术点
- `openai` SDK 1.68.2，通过修改 `base_url` 指向 DeepSeek API
- 模型：`deepseek-chat`，温度 0.7，最大 token 数 1024
- 使用 `python-dotenv` 加载 `.env` 配置

### 遇到的问题
- **API 兼容性**：DeepSeek 的 API 与 OpenAI 基本兼容，但部分高级参数（如 `top_p`）行为略有差异。初期统一只用 `temperature` 和 `max_tokens` 两个核心参数

### 踩坑记录
- `base_url` 结尾不要带 `/v1/chat/completions`，SDK 会自动拼接路径。正确的写法是 `https://api.deepseek.com`
- 首次调用前务必确认 API 账户有余额，DeepSeek 的报错信息对余额不足提示不够明显

---

## v0.1.0 — 项目骨架 (2026-05-07)

**第一阶段：FastAPI 基础搭建**

### 新增功能
- FastAPI 应用初始化，使用 Uvicorn 作为 ASGI 服务器
- 虚拟环境（venv）创建和管理
- `requirements.txt` 核心依赖清单
- `.env` 配置文件（API 密钥集中管理）
- `.gitignore` 排除虚拟环境、缓存、敏感文件
- `/` 根路由健康检查
- 项目目录结构规划：`app/services/skills/` 三层架构

### 技术点
- FastAPI 0.115.6，Uvicorn 开发模式 `reload=True`
- 项目分层思路：`main.py`（路由层）→ `app/services/`（业务逻辑层）→ `app/services/skills/`（功能模块层）

### 架构决策
- **为什么选 FastAPI 而不是 Flask？** FastAPI 原生支持异步、自动生成 API 文档（Swagger UI）、类型校验（Pydantic），更适合 AI 应用的 SSE 流式场景
- **为什么不用数据库？** 项目定位是教学和实践，先用文件系统和内存存储，降低上手复杂度
- **Skill 目录为什么提前建好？** 虽然前几个阶段用不上，但提前规划好目录结构有助于保持代码组织的一致性，避免后期大规模重构

---

## 依赖清单

| 包名 | 版本 | 用途 |
|------|------|------|
| fastapi | 0.115.6 | Web 框架 |
| uvicorn | 0.34.0 | ASGI 服务器 |
| python-dotenv | 1.0.1 | 环境变量配置 |
| openai | 1.68.2 | LLM & 嵌入 API 客户端 |
| pypdf | 5.6.0 | PDF 文本提取 |
| python-multipart | 0.0.20 | 文件上传解析 |
| langchain | 0.3.22 | 文本分块 |
| langchain-community | 0.3.20 | ChromaDB 集成桥 |
| langchain-openai | 0.3.13 | LangChain-OpenAI 桥接 |
| chromadb | 1.5.9 | 向量数据库 |

---

> **关于本日志：** 每个阶段的"遇到的问题"和"踩坑记录"来自实际开发过程中的真实记录。如果你在学习本项目时遇到类似问题，希望这些记录能帮你少走弯路。
