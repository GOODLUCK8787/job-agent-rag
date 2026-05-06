/* ===== Job Agent RAG — 前端逻辑 ===== */

const API = {
    chat: '/chat',
    chatStream: '/chat-stream',
    ragChat: '/rag-chat',
    ragChatStream: '/rag-chat-stream',
    upload: '/upload',
    analyzeJd: '/analyze-jd',
    interviewStart: '/interview/start',
    interviewReply: '/interview/reply',
};

// ===== 设置 (localStorage) =====
const SETTINGS_KEYS = ['job_agent_api_key', 'job_agent_base_url', 'job_agent_model'];

function getApiConfig() {
    return {
        api_key: localStorage.getItem('job_agent_api_key') || '',
        base_url: localStorage.getItem('job_agent_base_url') || '',
        model: localStorage.getItem('job_agent_model') || '',
    };
}

function saveApiConfig(key, base_url, model) {
    if (key) localStorage.setItem('job_agent_api_key', key);
    else localStorage.removeItem('job_agent_api_key');
    if (base_url) localStorage.setItem('job_agent_base_url', base_url);
    else localStorage.removeItem('job_agent_base_url');
    if (model) localStorage.setItem('job_agent_model', model);
    else localStorage.removeItem('job_agent_model');
}

function injectApiConfig(body) {
    const config = getApiConfig();
    if (config.api_key) body.api_key = config.api_key;
    if (config.base_url) body.base_url = config.base_url;
    if (config.model) body.model = config.model;
    return body;
}

// ===== 导航 =====
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const page = btn.dataset.page;
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById('page-' + page).classList.add('active');
        if (page === 'settings') loadSettingsForm();
    });
});

// ===== 对话页 =====
const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const chatSend = document.getElementById('chat-send');
let chatMode = 'chat'; // 'chat' | 'rag'

document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        chatMode = btn.dataset.mode;
    });
});

function addMessage(role, content) {
    const emptyState = chatMessages.querySelector('.empty-state');
    if (emptyState) emptyState.remove();

    const div = document.createElement('div');
    div.className = 'message ' + role;
    div.innerHTML = `
        <div class="msg-avatar">${role === 'user' ? '我' : 'AI'}</div>
        <div class="msg-content">${escapeHtml(content)}</div>
    `;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return div;
}

function addLoading() {
    const emptyState = chatMessages.querySelector('.empty-state');
    if (emptyState) emptyState.remove();

    const div = document.createElement('div');
    div.className = 'loading-msg';
    div.innerHTML = '<span class="spinner"></span> AI 正在思考...';
    div.id = 'loading-indicator';
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeLoading() {
    const el = document.getElementById('loading-indicator');
    if (el) el.remove();
}

async function sendChatStream() {
    const message = chatInput.value.trim();
    if (!message) return;

    chatInput.value = '';
    chatSend.disabled = true;
    addMessage('user', message);
    addLoading();

    try {
        const endpoint = chatMode === 'rag' ? API.ragChatStream : API.chatStream;
        const body = injectApiConfig(chatMode === 'rag' ? { query: message } : { message: message });

        const resp = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });

        if (!resp.ok) {
            removeLoading();
            addMessage('assistant', '请求失败：HTTP ' + resp.status);
            chatSend.disabled = false;
            chatInput.focus();
            return;
        }

        removeLoading();
        const assistantDiv = addMessage('assistant', '');
        const contentEl = assistantDiv.querySelector('.msg-content');
        let sourcesShown = false;

        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop();

            for (const line of lines) {
                if (!line.startsWith('data: ')) continue;
                const payload = line.slice(6).trim();
                if (payload === '[DONE]') continue;

                try {
                    const data = JSON.parse(payload);
                    if (data.error) {
                        contentEl.textContent += '[错误：' + data.error + ']';
                    }
                    if (data.sources && !sourcesShown) {
                        sourcesShown = true;
                        const badge = document.createElement('div');
                        badge.className = 'sources-badge';
                        badge.textContent = '来源：' + data.sources.length + ' 个文档片段';
                        assistantDiv.insertBefore(badge, contentEl);
                    }
                    if (data.token) {
                        contentEl.textContent += data.token;
                    }
                } catch (e) { /* 跳过解析失败的行 */ }
            }
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        if (!contentEl.textContent.trim()) {
            contentEl.textContent = '（无响应）';
        }
    } catch (e) {
        removeLoading();
        addMessage('assistant', '请求失败：' + e.message);
    }
    chatSend.disabled = false;
    chatInput.focus();
}

chatSend.addEventListener('click', sendChatStream);
chatInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChatStream(); }
});

// ===== 上传页 =====
const uploadZone = document.getElementById('upload-zone');
const uploadFileInput = document.getElementById('upload-file-input');
const uploadResult = document.getElementById('upload-result');

uploadZone.addEventListener('click', () => uploadFileInput.click());
uploadFileInput.addEventListener('change', () => {
    if (uploadFileInput.files.length) doUpload(uploadFileInput.files[0]);
});

uploadZone.addEventListener('dragover', e => { e.preventDefault(); uploadZone.classList.add('dragover'); });
uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragover'));
uploadZone.addEventListener('drop', e => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    if (e.dataTransfer.files.length) doUpload(e.dataTransfer.files[0]);
});

async function doUpload(file) {
    uploadResult.style.display = 'block';
    uploadResult.innerHTML = '<div style="text-align:center;"><span class="spinner"></span> 正在上传并处理...</div>';

    const form = new FormData();
    form.append('file', file);
    try {
        const resp = await fetch(API.upload, { method: 'POST', body: form });
        const data = await resp.json();
        uploadResult.innerHTML = `
            <div class="result-row"><span class="label">文件名</span><span>${escapeHtml(data.filename)}</span></div>
            <div class="result-row"><span class="label">字符数</span><span>${data.total_chars}</span></div>
            <div class="result-row"><span class="label">分块数</span><span>${data.chunk_count}</span></div>
            <div class="result-row"><span class="label">状态</span><span class="badge success">已入库</span></div>
        `;
    } catch (e) {
        uploadResult.innerHTML = '<p style="color:var(--danger);">上传失败：' + e.message + '</p>';
    }
}

// ===== JD 匹配页 =====
const jdFileInput = document.getElementById('jd-file-input');
const resumeFileInput = document.getElementById('resume-file-input');
const jdUploadCard = document.getElementById('jd-upload-card');
const resumeUploadCard = document.getElementById('resume-upload-card');
const analyzeBtn = document.getElementById('analyze-btn');
const analysisResult = document.getElementById('analysis-result');
let jdFile = null, resumeFile = null;

jdUploadCard.addEventListener('click', () => jdFileInput.click());
resumeUploadCard.addEventListener('click', () => resumeFileInput.click());

jdFileInput.addEventListener('change', () => {
    jdFile = jdFileInput.files[0];
    document.getElementById('jd-filename').textContent = jdFile ? jdFile.name : '点击选择文件';
    if (jdFile) jdUploadCard.classList.add('has-file');
    checkAnalyzeReady();
});

resumeFileInput.addEventListener('change', () => {
    resumeFile = resumeFileInput.files[0];
    document.getElementById('resume-filename').textContent = resumeFile ? resumeFile.name : '点击选择文件';
    if (resumeFile) resumeUploadCard.classList.add('has-file');
    checkAnalyzeReady();
});

function checkAnalyzeReady() {
    analyzeBtn.disabled = !(jdFile && resumeFile);
}

analyzeBtn.addEventListener('click', async () => {
    if (!jdFile || !resumeFile) return;

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = '分析中...';
    analysisResult.style.display = 'block';
    analysisResult.innerHTML = '<div style="text-align:center;"><span class="spinner"></span> AI 正在分析匹配度...</div>';

    const form = new FormData();
    form.append('jd_file', jdFile);
    form.append('resume_file', resumeFile);

    try {
        const resp = await fetch(API.analyzeJd, { method: 'POST', body: form });
        const data = await resp.json();
        analysisResult.innerHTML = markdownToHtml(data.analysis);
    } catch (e) {
        analysisResult.innerHTML = '<p style="color:var(--danger);">分析失败：' + e.message + '</p>';
    }
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = '开始分析';
});

// ===== 面试页 =====
const interviewStartDiv = document.getElementById('interview-start');
const interviewChatDiv = document.getElementById('interview-chat');
const interviewInputRow = document.getElementById('interview-input-row');
const interviewDirectionInput = document.getElementById('interview-direction');
const interviewStartBtn = document.getElementById('interview-start-btn');
const interviewAnswerInput = document.getElementById('interview-answer');
const interviewSendBtn = document.getElementById('interview-send-btn');
let interviewId = null;
let interviewDone = false;

interviewStartBtn.addEventListener('click', async () => {
    const direction = interviewDirectionInput.value.trim();
    if (!direction) return;

    interviewStartBtn.disabled = true;
    interviewStartBtn.textContent = '生成中...';

    try {
        const resp = await fetch(API.interviewStart, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction }),
        });
        const data = await resp.json();
        interviewId = data.interview_id;
        interviewDone = false;

        interviewStartDiv.style.display = 'none';
        interviewChatDiv.style.display = 'block';
        interviewChatDiv.innerHTML = '';
        interviewInputRow.style.display = 'flex';

        addInterviewMsg('interviewer', '**面试方向：**' + direction + '\n\n**第 1 题：**' + data.question);
    } catch (e) {
        addInterviewMsg('interviewer', '启动失败：' + e.message);
    }
    interviewStartBtn.disabled = false;
    interviewStartBtn.textContent = '开始面试';
});

async function sendInterviewAnswer() {
    const answer = interviewAnswerInput.value.trim();
    if (!answer || interviewDone) return;

    interviewAnswerInput.value = '';
    interviewSendBtn.disabled = true;
    addInterviewMsg('candidate', answer);

    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'loading-msg';
    loadingDiv.innerHTML = '<span class="spinner"></span> 面试官正在评估...';
    loadingDiv.id = 'interview-loading';
    interviewChatDiv.appendChild(loadingDiv);
    interviewChatDiv.scrollTop = interviewChatDiv.scrollHeight;

    try {
        const resp = await fetch(API.interviewReply, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ interview_id: interviewId, answer }),
        });
        const data = await resp.json();
        removeInterviewLoading();

        let msg = '';
        if (data.score !== undefined) {
            msg += '**评分：' + data.score + '/10**\n\n';
        }
        if (data.feedback) {
            msg += data.feedback + '\n\n';
        }

        if (data.finished) {
            interviewDone = true;
            interviewInputRow.style.display = 'none';
            if (data.summary) {
                msg += '\n---\n\n' + data.summary;
            } else {
                msg += '面试结束，感谢参与！';
            }
            addInterviewMsg('interviewer', msg);
        } else if (data.follow_up_question) {
            msg += '**追问：**' + data.follow_up_question;
            addInterviewMsg('interviewer', msg);
        }
    } catch (e) {
        removeInterviewLoading();
        addInterviewMsg('interviewer', '请求失败：' + e.message);
    }
    interviewSendBtn.disabled = false;
    if (!interviewDone) interviewAnswerInput.focus();
}

function addInterviewMsg(type, content) {
    const div = document.createElement('div');
    div.className = 'interview-msg ' + type;
    div.innerHTML = markdownToHtml(content);
    interviewChatDiv.appendChild(div);
    interviewChatDiv.scrollTop = interviewChatDiv.scrollHeight;
}

function removeInterviewLoading() {
    const el = document.getElementById('interview-loading');
    if (el) el.remove();
}

interviewSendBtn.addEventListener('click', sendInterviewAnswer);
interviewAnswerInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendInterviewAnswer(); }
});

// ===== 设置页 =====
function loadSettingsForm() {
    const config = getApiConfig();
    document.getElementById('setting-api-key').value = config.api_key;
    document.getElementById('setting-base-url').value = config.base_url;
    document.getElementById('setting-model').value = config.model;
    updateSettingsStatus();
}

function updateSettingsStatus() {
    const config = getApiConfig();
    const statusEl = document.getElementById('settings-status');
    if (config.api_key || config.base_url || config.model) {
        statusEl.textContent = '已启用自定义配置';
        statusEl.className = 'settings-status saved';
    } else {
        statusEl.textContent = '使用 .env 默认配置';
        statusEl.className = 'settings-status';
    }
}

document.getElementById('settings-save').addEventListener('click', () => {
    const key = document.getElementById('setting-api-key').value.trim();
    const base_url = document.getElementById('setting-base-url').value.trim();
    const model = document.getElementById('setting-model').value.trim();
    saveApiConfig(key, base_url, model);
    updateSettingsStatus();
    showToast('设置已保存');
});

document.getElementById('settings-clear').addEventListener('click', () => {
    SETTINGS_KEYS.forEach(k => localStorage.removeItem(k));
    document.getElementById('setting-api-key').value = '';
    document.getElementById('setting-base-url').value = '';
    document.getElementById('setting-model').value = '';
    updateSettingsStatus();
    showToast('设置已清除');
});

function showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 2000);
}

// ===== 工具函数 =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function markdownToHtml(text) {
    if (!text) return '';
    let html = escapeHtml(text);
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/### (.+)/g, '<h3>$1</h3>');
    html = html.replace(/---/g, '<hr style="border-color:var(--border);margin:12px 0;">');
    html = html.replace(/^- (.+)/gm, '&bull; $1');
    html = html.replace(/\n/g, '<br>');
    return html;
}
