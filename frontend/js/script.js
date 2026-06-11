let apiBridge = window.pywebview ? window.pywebview.api : null;

window.addEventListener('pywebviewready', function() {
    apiBridge = window.pywebview.api;
    checkApiKey();
});

const elements = {
    messages: document.getElementById('chat-messages'),
    input: document.getElementById('chat-input'),
    btnSend: document.getElementById('btn-send'),
    btnReset: document.getElementById('btn-reset'),
    btnSettings: document.getElementById('btn-settings'),
    modal: document.getElementById('settings-modal'),
    btnSaveSettings: document.getElementById('btn-save-settings'),
    providerSelect: document.getElementById('provider-select'),
    apiKeyInput: document.getElementById('api-key-input'),
    slotsList: document.getElementById('slots-list')
};

async function checkApiKey() {
    if(!apiBridge) return;
    const hasKey = await apiBridge.has_api_key();
    if(!hasKey) {
        elements.modal.classList.remove('hidden');
    } else {
        updateSlots();
    }
}

// 窗口缩放逻辑
let isResizing = false;
let currentEdge = null;
let startX, startY;
let startWidth, startHeight;
let resizeTimeout;

document.querySelectorAll('.resize-handle').forEach(handle => {
    handle.addEventListener('mousedown', (e) => {
        isResizing = true;
        currentEdge = e.target.dataset.edge;
        startX = e.screenX;
        startY = e.screenY;
        startWidth = window.outerWidth;
        startHeight = window.outerHeight;
        document.body.style.cursor = window.getComputedStyle(e.target).cursor;
        e.preventDefault();
    });
});

document.addEventListener('mousemove', (e) => {
    if (!isResizing || !apiBridge) return;
    if (resizeTimeout) return;
    
    const dx = e.screenX - startX;
    const dy = e.screenY - startY;
    
    let newWidth = startWidth;
    let newHeight = startHeight;

    if (currentEdge.includes('e')) newWidth = startWidth + dx;
    if (currentEdge.includes('s')) newHeight = startHeight + dy;
    
    resizeTimeout = setTimeout(() => {
        if (newWidth >= 800 && newHeight >= 600) {
            apiBridge.resize_window(newWidth, newHeight);
        }
        resizeTimeout = null;
    }, 40); // 25fps IPC
});

document.addEventListener('mouseup', () => {
    if (isResizing) {
        isResizing = false;
        currentEdge = null;
        document.body.style.cursor = 'default';
    }
});

function addMessage(role, content) {
    const div = document.createElement('div');
    div.className = `message ${role}`;
    
    const prefix = role === 'user' ? '你：' : '巧乐兹老师：';
    const strong = document.createElement('strong');
    strong.textContent = prefix;
    
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.appendChild(strong);
    bubble.appendChild(document.createTextNode(content));
    
    div.appendChild(bubble);
    elements.messages.appendChild(div);
    elements.messages.scrollTop = elements.messages.scrollHeight;
}

async function sendMessage() {
    const text = elements.input.value.trim();
    if(!text) return;

    addMessage('user', text);
    elements.input.value = '';
    
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message assistant loading';
    loadingDiv.innerHTML = '<div class="bubble">思考中...</div>';
    elements.messages.appendChild(loadingDiv);
    elements.messages.scrollTop = elements.messages.scrollHeight;

    try {
        const reply = await apiBridge.send_message(text);
        loadingDiv.remove();
        addMessage('assistant', reply);
        updateSlots();
    } catch(e) {
        loadingDiv.remove();
        addMessage('assistant', "出错了，请检查网络或 API Key 设置。");
    }
}

async function updateSlots() {
    if(!apiBridge) return;
    const slots = await apiBridge.get_slots();
    elements.slotsList.innerHTML = '';
    for(const key in slots) {
        const slot = slots[key];
        const status = slot.filled ? '✅' : '🔲';
        const valStr = slot.filled ? slot.value : '(未填)';
        const li = document.createElement('li');
        li.className = 'history-item';
        li.innerHTML = `${status} ${slot.label}: <br><small style="color: var(--zju-blue);">${valStr}</small>`;
        elements.slotsList.appendChild(li);
    }
}

elements.btnSend.addEventListener('click', sendMessage);
elements.input.addEventListener('keypress', (e) => {
    if(e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

elements.btnReset.addEventListener('click', async () => {
    if(apiBridge) {
        await apiBridge.reset_chat();
        elements.messages.innerHTML = `<div class="message assistant"><div class="bubble"><strong>巧乐兹老师：</strong>已重置对话。说吧，你考了多少分？</div></div>`;
        updateSlots();
    }
});

elements.btnSettings.addEventListener('click', async () => {
    if(apiBridge) {
        const config = await apiBridge.get_config();
        if(config.api_key && config.api_key !== 'sk-none') {
            elements.apiKeyInput.value = config.api_key;
        }
        elements.providerSelect.value = config.provider;
    }
    elements.modal.classList.remove('hidden');
});

elements.btnSaveSettings.addEventListener('click', async () => {
    const provider = elements.providerSelect.value;
    const apiKey = elements.apiKeyInput.value.trim();
    if(!apiKey) {
        alert("请输入 API Key");
        return;
    }
    if(apiBridge) {
        await apiBridge.save_settings(provider, apiKey);
        elements.modal.classList.add('hidden');
        addMessage('assistant', `API Key 已更新，现在可以开始咨询了。`);
    }
});
