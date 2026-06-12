// UI 交互与业务逻辑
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

window.checkApiKey = async function() {
    if(!apiBridge) return;
    const hasKey = await apiBridge.has_api_key();
    if(!hasKey) {
        elements.modal.classList.remove('hidden');
    } else {
        updateSlots();
    }
};

function addMessage(role, content) {
    const div = document.createElement('div');
    div.className = `message ${role}`;
    
    const prefix = role === 'user' ? '你：' : '张雪峰老师：';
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
        const status = slot.filled ? '✅' : '❌';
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
        elements.messages.innerHTML = `<div class="message assistant"><div class="bubble"><strong>张雪峰老师：</strong>行了，前面的废话翻篇了。重新报上你的省份、分数、位次和选科，咱们从头捋。别再犯迷糊。</div></div>`;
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
        elements.providerSelect.dispatchEvent(new Event('change'));
    }
    elements.modal.classList.remove('hidden');
});

elements.providerSelect.addEventListener('change', () => {
    const provider = elements.providerSelect.value;
    if (provider !== 'deepseek') {
        elements.apiKeyInput.placeholder = '暂时不支持';
        elements.apiKeyInput.disabled = true;
        elements.apiKeyInput.value = '';
    } else {
        elements.apiKeyInput.placeholder = '请输入sk=......';
        elements.apiKeyInput.disabled = false;
    }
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
