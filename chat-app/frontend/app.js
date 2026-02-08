/**
 * AI DevOps 助手 - 前端應用程式
 */

// 設定
const API_BASE_URL = 'http://localhost:8000';

// 狀態
let isProcessing = false;
const conversationHistory = [];

// DOM 元素
const chatForm = document.getElementById('chatForm');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const messagesContainer = document.getElementById('messages');
const toolsList = document.getElementById('toolsList');
const statusIndicator = document.getElementById('statusIndicator');

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

async function initApp() {
    // 載入可用工具
    await loadTools();

    // 設定表單提交
    chatForm.addEventListener('submit', handleSubmit);

    // 自動調整輸入框高度
    userInput.addEventListener('input', autoResize);

    // Enter 發送（Shift+Enter 換行）
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            chatForm.dispatchEvent(new Event('submit'));
        }
    });
}

async function loadTools() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/tools`);
        const data = await response.json();

        if (data.tools && data.tools.length > 0) {
            toolsList.innerHTML = data.tools
                .map(tool => `<li title="${tool.description}">${tool.name}</li>`)
                .join('');
            setStatus('connected', '已連線');
        } else if (data.error) {
            setStatus('error', 'MCP 未連線');
            toolsList.innerHTML = '<li>請啟動 MCP Server</li>';
        }
    } catch (error) {
        setStatus('error', '後端未連線');
        toolsList.innerHTML = '<li>請啟動後端服務</li>';
    }
}

function setStatus(state, text) {
    statusIndicator.className = `status-indicator ${state}`;
    statusIndicator.querySelector('.status-text').textContent = text;
}

async function handleSubmit(e) {
    e.preventDefault();

    const message = userInput.value.trim();
    if (!message || isProcessing) return;

    // 清空輸入
    userInput.value = '';
    autoResize();

    // 加入使用者訊息
    addMessage('user', message);
    conversationHistory.push({ role: 'user', content: message });

    // 開始處理
    isProcessing = true;
    sendButton.disabled = true;

    // 建立助手訊息容器
    const assistantMessage = addMessage('assistant', '', true);
    const contentDiv = assistantMessage.querySelector('.message-content');

    try {
        await streamChat(conversationHistory, contentDiv);
    } catch (error) {
        contentDiv.innerHTML = `<p style="color: var(--accent-error);">錯誤：${error.message}</p>`;
    }

    isProcessing = false;
    sendButton.disabled = false;
    userInput.focus();
}

function addMessage(role, content, isLoading = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const avatar = role === 'user' ? '👤' : '🤖';

    messageDiv.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            ${isLoading ? '<div class="loading"><span></span><span></span><span></span></div>' : formatContent(content)}
        </div>
    `;

    messagesContainer.appendChild(messageDiv);
    scrollToBottom();

    return messageDiv;
}

async function streamChat(messages, contentDiv) {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ messages }),
    });

    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let collectedContent = '';
    let toolCallsHtml = '';

    // 移除 loading 動畫
    contentDiv.innerHTML = '';

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
            if (line.startsWith('data: ')) {
                try {
                    const data = JSON.parse(line.slice(6));

                    switch (data.type) {
                        case 'content':
                            collectedContent += data.content;
                            contentDiv.innerHTML = toolCallsHtml + formatContent(collectedContent);
                            scrollToBottom();
                            break;

                        case 'tool_call':
                            toolCallsHtml += `
                                <div class="tool-call">
                                    <div class="tool-call-header">執行工具: ${data.name}</div>
                                    <code>${data.arguments}</code>
                                </div>
                            `;
                            contentDiv.innerHTML = toolCallsHtml + formatContent(collectedContent);
                            scrollToBottom();
                            break;

                        case 'tool_result':
                            toolCallsHtml += `
                                <div class="tool-result">
                                    <strong>${data.name} 結果：</strong>
                                    <pre>${escapeHtml(data.result)}</pre>
                                </div>
                            `;
                            contentDiv.innerHTML = toolCallsHtml + formatContent(collectedContent);
                            scrollToBottom();
                            break;

                        case 'done':
                            // 儲存助手回應到歷史
                            if (collectedContent) {
                                conversationHistory.push({
                                    role: 'assistant',
                                    content: collectedContent,
                                });
                            }
                            break;
                    }
                } catch (e) {
                    // 忽略 JSON 解析錯誤
                }
            }
        }
    }
}

function formatContent(content) {
    if (!content) return '';

    // 簡單的 Markdown 轉換
    let html = escapeHtml(content);

    // 程式碼區塊
    html = html.replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');

    // 行內程式碼
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

    // 粗體
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

    // 斜體
    html = html.replace(/\*([^*]+)\*/g, '<em>$1</em>');

    // 換行
    html = html.replace(/\n/g, '<br>');

    // 列表
    html = html.replace(/<br>- /g, '</p><ul><li>');
    html = html.replace(/<br>(\d+)\. /g, '</p><ol><li>');

    return `<p>${html}</p>`;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function autoResize() {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + 'px';
}

function scrollToBottom() {
    const chatContainer = document.getElementById('chatContainer');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}
