const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const chatSend = document.getElementById('chat-send');
const serverSelect = document.getElementById('server-select');

serverSelect.addEventListener('change', (e) => {
    state.selectedServerId = e.target.value;
    refreshChat();
});

function refreshChat() {
    if (state.selectedServerId) {
        // Clear welcome if first message
        const welcome = document.querySelector('.chat-welcome');
        if (welcome) welcome.style.display = 'none';
    }
}

async function handleSend() {
    const prompt = chatInput.value.trim();
    if (!prompt || !state.selectedServerId) return;

    appendMessage('user', prompt);
    chatInput.value = '';
    
    const loadingId = appendMessage('agent', 'Thinking...', 'loading');

    try {
        const result = await API.execute(state.selectedServerId, prompt);
        removeMessage(loadingId);

        appendMessage('agent', result.explanation);

        if (result.output) {
            appendCommandBlock(result.commands, result.output);
        }

        if (result.blocked_commands && result.blocked_commands.length > 0) {
            appendBlockedWarning(result.blocked_commands);
        }
    } catch (err) {
        removeMessage(loadingId);
        appendMessage('agent', `Error: ${err.message}`, 'error');
    }
}

chatSend.addEventListener('click', handleSend);
chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') handleSend();
});

function appendMessage(role, text, type = '') {
    const msgId = 'msg-' + Date.now();
    const div = document.createElement('div');
    div.id = msgId;
    div.className = `chat-message ${role} ${type}`;
    div.textContent = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return msgId;
}

function removeMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function appendCommandBlock(commands, output) {
    const div = document.createElement('div');
    div.className = 'command-block';
    
    let html = '<button class="copy-btn">Copy</button>';
    commands.forEach(cmd => {
        html += `<div class="command-line">$ ${cmd}</div>`;
    });
    html += `<pre class="command-output">${output}</pre>`;
    
    div.innerHTML = html;
    
    const copyBtn = div.querySelector('.copy-btn');
    copyBtn.addEventListener('click', () => {
        const textToCopy = commands.join('\n') + '\n\n' + output;
        navigator.clipboard.writeText(textToCopy).then(() => {
            copyBtn.textContent = 'Copied!';
            copyBtn.classList.add('copied');
            setTimeout(() => {
                copyBtn.textContent = 'Copy';
                copyBtn.classList.remove('copied');
            }, 2000);
        });
    });

    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function appendBlockedWarning(commands) {
    const div = document.createElement('div');
    div.className = 'chat-message agent error';
    div.style.background = 'rgba(253, 203, 110, 0.1)';
    div.style.color = 'var(--warning)';
    div.style.border = '1px solid var(--warning)';
    div.innerHTML = `<strong>⚠️ Blocked Commands:</strong><br>${commands.join('<br>')}`;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

document.addEventListener('click', (e) => {
    if (e.target.classList.contains('example-btn')) {
        chatInput.value = e.target.textContent;
        handleSend();
    }
});
