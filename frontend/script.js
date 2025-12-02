// 实时预览
const markdownInput = document.getElementById('markdownInput');
const htmlPreview = document.getElementById('htmlPreview');
const exportBtn = document.getElementById('exportBtn');
const polishBtn = document.getElementById('polishBtn');

// 配置 marked.js
marked.setOptions({
    renderer: new marked.Renderer(),
    highlight: function(code, language) {
        const validLanguage = hljs.getLanguage(language) ? language : 'plaintext';
        return hljs.highlight(code, { language: validLanguage }).value;
    },
    langPrefix: 'hljs language-', // highlight.js css expects a top-level 'hljs' class.
    pedantic: false,
    gfm: true,
    breaks: false,
    sanitize: false,
    smartLists: true,
    smartypants: false,
    xhtml: false
});

// 实时更新预览
markdownInput.addEventListener('input', function() {
    const markdownText = this.value;
    const html = marked.parse(markdownText);
    htmlPreview.innerHTML = html;
    
    // 重新执行 highlight.js
    hljs.highlightAll();
});

// 导出为 Word
exportBtn.addEventListener('click', async function() {
    const markdownText = markdownInput.value;
    
    if (!markdownText.trim()) {
        alert('请先输入 Markdown 文本');
        return;
    }
    
    try {
        // 创建表单数据
        const formData = new FormData();
        formData.append('markdown_text', markdownText);
        
        // 发送请求到后端
        const response = await fetch('http://localhost:8000/convert', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            // 处理下载
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'output.docx';
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
        } else {
            alert('转换失败，请稍后重试');
        }
    } catch (error) {
        console.error('转换错误:', error);
        alert('转换失败，请确保后端服务正在运行');
    }
});

// AI 润色功能
polishBtn.addEventListener('click', async function() {
    const markdownText = markdownInput.value;
    
    if (!markdownText.trim()) {
        alert('请先输入 Markdown 文本');
        return;
    }
    
    try {
        // 显示润色中状态
        polishBtn.textContent = '润色中...';
        polishBtn.disabled = true;
        
        // 创建表单数据
        const formData = new FormData();
        formData.append('markdown_text', markdownText);
        
        // 发送请求到后端
        const response = await fetch('http://localhost:8000/polish', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const result = await response.json();
            
            if (result.success) {
                // 更新编辑器内容
                markdownInput.value = result.polished_text;
                // 手动触发预览更新
                const event = new Event('input');
                markdownInput.dispatchEvent(event);
            } else {
                alert('润色失败: ' + result.error);
            }
        } else {
            alert('润色失败，请稍后重试');
        }
    } catch (error) {
        console.error('润色错误:', error);
        alert('润色失败，请确保后端服务正在运行');
    } finally {
        // 恢复按钮状态
        polishBtn.textContent = '✨ AI 润色';
        polishBtn.disabled = false;
    }
});

// 支持拖拽文件导入
document.addEventListener('dragover', function(e) {
    e.preventDefault();
});

document.addEventListener('drop', function(e) {
    e.preventDefault();
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        const file = files[0];
        if (file.name.endsWith('.md')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                markdownInput.value = e.target.result;
                // 手动触发预览更新
                const event = new Event('input');
                markdownInput.dispatchEvent(event);
            };
            reader.readAsText(file);
        }
    }
});
