"""
Interview Simulator Skill

多轮技术面试 Agent。这是项目第一个有状态的 Skill：
- 维护面试会话（内存字典）
- 根据用户回答质量动态调整问题
- 支持追问和评分

与普通 /chat 的核心区别：有 state，有回合，有记忆。
"""

import uuid
from app.services.llm_service import chat_with_system

# 内存存储所有面试会话（生产环境应换 Redis/DB）
_sessions: dict[str, dict] = {}

MAX_ROUNDS = 5

FIRST_QUESTION_PROMPT = """你是一个技术面试官，正在为大学生实习岗位进行面试。

候选人面试方向：{direction}

请直接出一道技术面试题，要求：
- 难度适合大三/大四学生，从基础概念开始
- 问题要具体，能考察候选人对原理的理解
- 面向实习岗位，不要问架构设计等高级问题
- 只输出问题本身，一行即可，不要加任何前缀"""

ANALYSIS_PROMPT = """你是一个技术面试官，正在面试一位大学生实习岗位候选人。
你的风格：专业但友善，严格但不打压，适合校园招聘场景。

面试方向：{direction}
当前是第 {round} 轮面试（共 {max_rounds} 轮）

{history}

---
请根据以上面试历史，分析候选人刚才的回答。按以下格式输出（严格遵守）：

SCORE: X/10（1=完全错误，5=基本正确但浅，8=有深度，10=完美）
FEEDBACK: 简短评价（2-3句），先肯定优点，再指出不足
NEXT: 下一道题（或 DONE）

出题规则：
- 如果回答太浅（只说概念没讲原理、没有具体例子）：针对同一话题追问更深的问题
- 如果回答充分（有原理、有实例、有深度）：换一个新话题
- 如果当前已是第{max_rounds}轮：输出 DONE 结束面试
- 追问不要超过2次同一话题
- 新问题不要和之前问过的重复"""


def _build_history_text(history: list[dict]) -> str:
    """把面试历史转成 LLM 可读的文本"""
    if not history:
        return "（面试刚开始，还没有问答记录）"

    parts = []
    for h in history:
        parts.append(
            f"第{h['round']}轮 - 问题：{h['question']}\n"
            f"候选人回答：{h['answer']}\n"
            f"上轮评分：{h.get('score', 'N/A')}/10 | 评语：{h.get('feedback', 'N/A')}"
        )
    return "\n\n".join(parts)


def start_interview(direction: str) -> dict:
    """开始新面试，生成第一道题"""
    interview_id = uuid.uuid4().hex[:8]

    prompt = FIRST_QUESTION_PROMPT.format(direction=direction)
    question = chat_with_system("请出题。", prompt).strip()

    session = {
        "direction": direction,
        "round": 1,
        "history": [],
        "current_question": question,
    }
    _sessions[interview_id] = session

    return {
        "interview_id": interview_id,
        "question": question,
        "round": 1,
    }


def process_answer(interview_id: str, answer: str) -> dict:
    """分析用户回答，决定追问还是结束"""
    session = _sessions.get(interview_id)
    if not session:
        return {"error": "面试会话不存在或已过期"}

    if session.get("finished"):
        return {"error": "该面试已结束"}

    rnd = session["round"]
    question = session["current_question"]

    # 记录本轮回答
    session["history"].append({
        "round": rnd,
        "question": question,
        "answer": answer,
    })

    history_text = _build_history_text(session["history"])
    prompt = ANALYSIS_PROMPT.format(
        direction=session["direction"],
        round=rnd,
        max_rounds=MAX_ROUNDS,
        history=history_text,
    )

    analysis = chat_with_system("请分析候选人这一轮的回答。", prompt)

    # 解析 LLM 输出
    score = 5
    feedback = ""
    next_q = ""

    for line in analysis.strip().split("\n"):
        line = line.strip()
        if line.upper().startswith("SCORE:"):
            try:
                score_str = line.replace("SCORE:", "").strip().split("/")[0].strip()
                score = int(score_str)
            except ValueError:
                score = 5
        elif line.upper().startswith("FEEDBACK:"):
            feedback = line.replace("FEEDBACK:", "").strip()
        elif line.upper().startswith("NEXT:"):
            next_q = line.replace("NEXT:", "").strip()

    # 更新 session
    session["history"][-1]["score"] = score
    session["history"][-1]["feedback"] = feedback

    is_done = next_q.upper() == "DONE" or rnd >= MAX_ROUNDS

    if is_done:
        session["finished"] = True
        return {
            "score": score,
            "feedback": feedback,
            "follow_up_question": None,
            "round": rnd,
            "finished": True,
            "total_rounds": rnd,
            "summary": _generate_summary(session),
        }

    # 下一轮
    session["round"] = rnd + 1
    session["current_question"] = next_q

    return {
        "score": score,
        "feedback": feedback,
        "follow_up_question": next_q,
        "round": rnd + 1,
        "finished": False,
    }


def _generate_summary(session: dict) -> str:
    """面试结束时生成总结"""
    direction = session["direction"]
    scores = [h.get("score", 5) for h in session["history"]]
    avg = sum(scores) / len(scores) if scores else 0

    history_text = _build_history_text(session["history"])
    prompt = f"""你是技术面试官，面试已结束。

面试方向：{direction}
平均分：{avg:.1f}/10

完整面试记录：
{history_text}

请给出一个总结性评价（150字以内），格式：
- 总评：一句话概括表现
- 亮点：1-2个
- 待提升：1-2个
- 建议：一句话学习建议"""

    return chat_with_system("请给出总结。", prompt).strip()
