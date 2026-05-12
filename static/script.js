function setBingBackground() {
    const url = `https://bing.img.run/rand.php?${Date.now()}`;
    document.body.style.backgroundImage = `url('${url}')`;
    document.body.style.backgroundSize = 'cover';
    document.body.style.backgroundPosition = 'center';
    document.body.style.backgroundRepeat = 'no-repeat';
    document.body.style.backgroundAttachment = 'fixed';
}

setBingBackground();
setInterval(setBingBackground, 30 * 60 * 1000);

document.addEventListener('DOMContentLoaded', () => {
    const refreshBgBtn = document.getElementById('refresh-bg-btn');
    if (refreshBgBtn) {
        refreshBgBtn.addEventListener('click', () => {
            setBingBackground();
        });
    }

    const tabItems = document.querySelectorAll('.nav-item');
    const tabContents = document.querySelectorAll('.tab-content');

    tabItems.forEach(item => {
        item.addEventListener('click', () => {
            const tab = item.dataset.tab;

            tabItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');

            tabContents.forEach(pane => {
                if (pane.id === tab) {
                    pane.classList.remove('hidden');
                } else {
                    pane.classList.add('hidden');
                }
            });

            if (tab === 'settings') {
                loadApiKeys();
            }
            if (tab === 'voices') {
                loadVoices();
            }
        });
    });

    const voiceSelect = document.getElementById('voice-select');
    const textInput = document.getElementById('text-input');
    const charCount = document.getElementById('char-count');
    const styleInput = document.getElementById('style-input');
    const formatSelect = document.getElementById('format-select');
    const generateBtn = document.getElementById('generate-btn');
    const resultArea = document.getElementById('result-area');
    const audioPlayer = document.getElementById('audio-player');
    const downloadLink = document.getElementById('download-link');

    const voiceDescription = document.getElementById('voice-description');
    const designText = document.getElementById('design-text');
    const designFormat = document.getElementById('design-format');
    const designGenerateBtn = document.getElementById('design-generate-btn');
    const designResult = document.getElementById('design-result');
    const designAudio = document.getElementById('design-audio');
    const designDownload = document.getElementById('design-download');

    const uploadBtn = document.getElementById('upload-btn');
    const cloneName = document.getElementById('clone-name');
    const cloneText = document.getElementById('clone-text');
    const cloneDesc = document.getElementById('clone-desc');
    const cloneFile = document.getElementById('clone-file');
    const fileWarning = document.getElementById('file-warning');

    const apiKeyInput = document.getElementById('api-key-input');
    const saveKeyBtn = document.getElementById('save-key-btn');
    const statusElement = document.getElementById('status');

    let savedApiKeys = [];

    function maskApiKey(key) {
        if (key.length <= 8) return '***';
        return key.substring(0, 4) + '***' + key.substring(key.length - 4);
    }

    function updateStatus(message, isError = false) {
        statusElement.textContent = message;
        statusElement.style.color = isError ? 'rgba(255, 77, 79, 0.9)' : 'rgba(24, 144, 255, 0.9)';
    }

    async function testApiKey(apiKey) {
        try {
            const response = await fetch('/api/test', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ api_key: apiKey })
            });

            if (response.ok) {
                return { success: true, message: 'API Key有效' };
            } else {
                const result = await response.json();
                return { success: false, message: result.message || 'API Key无效' };
            }
        } catch (e) {
            return { success: false, message: '连接失败' };
        }
    }

    async function loadApiKeys() {
        try {
            const response = await fetch('/api/keys');
            const data = await response.json();

            savedApiKeys = data.keys || [];

            const tableBody = document.getElementById('api-keys-table-body');
            if (savedApiKeys.length > 0) {
                tableBody.innerHTML = savedApiKeys.map(keyInfo => `
                    <tr data-key-id="${keyInfo.id}">
                        <td>
                            <button class="btn btn-secondary" onclick="useApiKey('${keyInfo.id}')">
                                <span class="btn-icon">✓</span>
                            </button>
                            <button class="btn btn-secondary" onclick="deleteApiKey('${keyInfo.id}')">
                                <span class="btn-icon">🗑️</span>
                            </button>
                        </td>
                        <td>${maskApiKey(keyInfo.key)}</td>
                        <td>${keyInfo.valid ? '✅ 有效' : '❌ 无效'}</td>
                        <td>${new Date(keyInfo.created_at).toLocaleString()}</td>
                    </tr>
                `).join('');
            } else {
                tableBody.innerHTML = '<tr><td colspan="4" class="table-empty">暂无数据</td></tr>';
            }
        } catch (e) {
            console.error("加载API Key失败", e);
        }
    }

    window.useApiKey = function(keyId) {
        const keyInfo = savedApiKeys.find(k => k.id === keyId);
        if (keyInfo) {
            localStorage.setItem('selectedApiKey', keyInfo.key);
            localStorage.setItem('selectedApiKeyId', keyId);
            updateStatus('已选择API Key: ' + maskApiKey(keyInfo.key));
            alert('已选择API Key: ' + maskApiKey(keyInfo.key));
        }
    };

    window.deleteApiKey = async function(keyId) {
        if (!confirm('确定要删除这个API Key吗？')) return;

        try {
            const response = await fetch(`/api/keys/${keyId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('删除成功！');
                loadApiKeys();
            } else {
                const result = await response.json();
                alert('删除失败: ' + (result.detail || result.message));
            }
        } catch (e) {
            alert('请求失败: ' + e.message);
        }
    };

    saveKeyBtn.addEventListener('click', async () => {
        const key = apiKeyInput.value.trim();
        if (!key) {
            return alert('请输入API Key');
        }

        saveKeyBtn.disabled = true;
        saveKeyBtn.innerHTML = '<span class="btn-icon">⏳</span> 验证中...';

        const result = await testApiKey(key);

        if (result.success) {
            if (confirm(`API Key验证成功！\n\n是否保存此API Key？\n\n${maskApiKey(key)}`)) {
                try {
                    const response = await fetch('/api/keys', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            key: key,
                            valid: true
                        })
                    });

                    if (response.ok) {
                        alert('API Key保存成功！');
                        apiKeyInput.value = '';
                        loadApiKeys();
                    } else {
                        const data = await response.json();
                        alert('保存失败: ' + (data.detail || data.message));
                    }
                } catch (e) {
                    alert('保存请求失败: ' + e.message);
                }
            }
        } else {
            alert('API Key验证失败: ' + result.message);
        }

        saveKeyBtn.disabled = false;
        saveKeyBtn.innerHTML = '<span class="btn-icon">💾</span> 验证并保存';
    });

    apiKeyInput.addEventListener('input', () => {
        const key = apiKeyInput.value.trim();
        if (!key) {
            updateStatus('请到设置配置API Key', true);
        } else {
            updateStatus('正在验证...');
            testApiKey(key).then(result => {
                if (result.success) {
                    updateStatus('API Key有效');
                } else {
                    updateStatus('API Key无效', true);
                }
            });
        }
    });

    textInput.addEventListener('input', () => {
        const len = textInput.value.length;
        charCount.textContent = `${len} / 500`;

        if (len > 500) {
            charCount.style.color = '#ff4d4f';
            charCount.style.fontWeight = 'bold';
        } else if (len > 400) {
            charCount.style.color = '#fa8c16';
            charCount.style.fontWeight = 'bold';
        } else {
            charCount.style.color = 'rgba(255, 255, 255, 0.7)';
            charCount.style.fontWeight = 'normal';
        }
    });

    cloneFile.addEventListener('change', async () => {
        const file = cloneFile.files[0];
        fileWarning.classList.add('hidden');
        fileWarning.textContent = '';

        if (!file) return;

        const objectUrl = URL.createObjectURL(file);
        const audio = new Audio(objectUrl);

        audio.addEventListener('loadedmetadata', () => {
            const duration = audio.duration;
            URL.revokeObjectURL(objectUrl);

            if (duration < 3) {
                fileWarning.textContent = `音频太短 (${duration.toFixed(1)}秒). 建议超过3秒`;
                fileWarning.classList.remove('hidden');
            } else if (duration > 30) {
                fileWarning.textContent = `音频太长 (${duration.toFixed(1)}秒). 建议少于30秒`;
                fileWarning.classList.remove('hidden');
            }
        });

        audio.addEventListener('error', () => {
            fileWarning.textContent = '无法读取音频文件，请检查格式';
            fileWarning.classList.remove('hidden');
        });
    });

    generateBtn.addEventListener('click', async () => {
        const text = textInput.value.trim();
        const voice = voiceSelect.value;
        const format = formatSelect.value;
        const style = styleInput.value.trim();

        if (!text) return alert('请输入文本内容');
        if (!voice) return alert('请选择音色');
        if (text.length > 500) return alert('文本长度超过限制！请输入500字以内的文本');

        let apiKey = localStorage.getItem('selectedApiKey');
        if (!apiKey) {
            return alert('请先在设置页面添加并选择API Key');
        }

        generateBtn.disabled = true;
        generateBtn.innerHTML = '<span class="btn-icon">⏳</span> 生成中...';
        resultArea.classList.add('hidden');

        try {
            const requestBody = {
                text: text,
                voice: voice,
                format: format,
                api_key: apiKey
            };

            if (style) {
                requestBody.style = style;
            }

            const response = await fetch('/api/tts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(requestBody)
            });

            const result = await response.json();

            if (response.ok) {
                audioPlayer.src = result.audio_url;
                downloadLink.href = result.audio_url;
                downloadLink.download = "";
                resultArea.classList.remove('hidden');
            } else {
                const errorMsg = typeof result.detail === 'object' ? JSON.stringify(result.detail) : result.detail;
                alert('生成失败: ' + errorMsg);
            }

        } catch (e) {
            alert('请求错误: ' + e.message);
        } finally {
            generateBtn.disabled = false;
            generateBtn.innerHTML = '<span class="btn-icon">✨</span> 生成语音';
        }
    });

    designGenerateBtn.addEventListener('click', async () => {
        const description = voiceDescription.value.trim();
        const text = designText.value.trim();
        const format = designFormat.value;

        if (!description) return alert('请输入音色描述');
        if (!text) return alert('请输入合成文本');

        let apiKey = localStorage.getItem('selectedApiKey');
        if (!apiKey) {
            return alert('请先在设置页面添加并选择API Key');
        }

        designGenerateBtn.disabled = true;
        designGenerateBtn.innerHTML = '<span class="btn-icon">⏳</span> 生成中...';
        designResult.classList.add('hidden');

        try {
            const response = await fetch('/api/voice-design', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    voice_description: description,
                    text: text,
                    format: format,
                    api_key: apiKey
                })
            });

            const result = await response.json();

            if (response.ok) {
                designAudio.src = result.audio_url;
                designDownload.href = result.audio_url;
                designDownload.download = "";
                designResult.classList.remove('hidden');
            } else {
                const errorMsg = typeof result.detail === 'object' ? JSON.stringify(result.detail) : result.detail;
                alert('生成失败: ' + errorMsg);
            }

        } catch (e) {
            alert('请求错误: ' + e.message);
        } finally {
            designGenerateBtn.disabled = false;
            designGenerateBtn.innerHTML = '<span class="btn-icon">🎨</span> 生成音色';
        }
    });

    uploadBtn.addEventListener('click', async () => {
        const name = cloneName.value.trim();
        const text = cloneText.value.trim();
        const desc = cloneDesc.value.trim();
        const file = cloneFile.files[0];

        if (!name || !text || !file) {
            return alert('请填写所有字段（名称、参考文本、音频文件）');
        }

        const nameRegex = /^[a-zA-Z0-9_-]+$/;
        if (!nameRegex.test(name)) {
            return alert('音色名称无效！只允许字母、数字、下划线和连字符');
        }

        if (name.length > 64) {
            return alert('音色名称过长！不能超过64字符');
        }

        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<span class="btn-icon">⏳</span> 上传中...';

        const formData = new FormData();
        formData.append('name', name);
        formData.append('reference_text', text);
        formData.append('description', desc);
        formData.append('file', file);

        try {
            const response = await fetch('/api/upload-voice', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                alert('上传成功！');
                cloneName.value = '';
                cloneText.value = '';
                cloneDesc.value = '';
                cloneFile.value = '';
                fileWarning.classList.add('hidden');
                loadVoices();
            } else {
                const errorMsg = typeof result.detail === 'object' ? JSON.stringify(result.detail) : result.detail;
                alert('上传失败: ' + errorMsg);
            }

        } catch (e) {
            alert('上传错误: ' + e.message);
        } finally {
            uploadBtn.disabled = false;
            uploadBtn.innerHTML = '<span class="btn-icon">📤</span> 上传音色';
        }
    });

    async function loadVoices() {
        try {
            const response = await fetch('/api/voices');
            const data = await response.json();

            voiceSelect.innerHTML = '<option value="" disabled selected>请选择音色</option>';

            if (data.preset && data.preset.length > 0) {
                const presetGroup = document.createElement('optgroup');
                presetGroup.label = "系统音色";
                data.preset.forEach(v => {
                    const opt = document.createElement('option');
                    opt.value = v.id;
                    opt.textContent = v.name;
                    presetGroup.appendChild(opt);
                });
                voiceSelect.appendChild(presetGroup);
            }

            if (data.custom && data.custom.length > 0) {
                const customGroup = document.createElement('optgroup');
                customGroup.label = "自定义音色";
                data.custom.forEach(v => {
                    const opt = document.createElement('option');
                    opt.value = v.name;
                    opt.textContent = v.name;
                    customGroup.appendChild(opt);
                });
                voiceSelect.appendChild(customGroup);
            }

            const tableBody = document.getElementById('voices-table-body');
            if (data.custom && data.custom.length > 0) {
                tableBody.innerHTML = data.custom.map(voice => `
                    <tr>
                        <td>
                            <button class="btn btn-secondary" onclick="deleteVoice('${voice.id}')">
                                <span class="btn-icon">🗑️</span>
                            </button>
                        </td>
                        <td>${voice.name}</td>
                        <td>${voice.reference_text}</td>
                        <td>${voice.status === 'ready' ? '✅ 就绪' : '⏳ 处理中'}</td>
                        <td>${new Date(voice.created_at).toLocaleString()}</td>
                    </tr>
                `).join('');
            } else {
                tableBody.innerHTML = '<tr><td colspan="5" class="table-empty">暂无数据</td></tr>';
            }

        } catch (e) {
            console.error("加载音色失败", e);
            voiceSelect.innerHTML = '<option disabled>加载失败</option>';
        }
    }

    window.deleteVoice = async function(voiceId) {
        if (!confirm('确定要删除这个音色吗？')) return;

        try {
            const response = await fetch(`/api/voices/${voiceId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('删除成功！');
                loadVoices();
            } else {
                const result = await response.json();
                const errorMsg = typeof result.detail === 'object' ? JSON.stringify(result.detail) : result.detail;
                alert('删除失败: ' + errorMsg);
            }

        } catch (e) {
            alert('请求失败: ' + e.message);
        }
    };

    const selectedApiKey = localStorage.getItem('selectedApiKey');
    if (selectedApiKey) {
        updateStatus('已选择API Key: ' + maskApiKey(selectedApiKey));
    } else {
        updateStatus('请到设置配置API Key', true);
    }

    loadVoices();
});
