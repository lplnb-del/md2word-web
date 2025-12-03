// 全局变量
const markdownInput = document.getElementById('markdownInput');
const htmlPreview = document.getElementById('htmlPreview');
const exportBtn = document.getElementById('exportBtn');
const polishBtn = document.getElementById('polishBtn');

// 认证相关变量
const loginBtn = document.getElementById('loginBtn');
const authModal = document.getElementById('authModal');
const closeModal = document.querySelector('.close');
const authForm = document.getElementById('authForm');
const switchBtn = document.getElementById('switchBtn');
const switchText = document.getElementById('switchText');
const registerFields = document.getElementById('registerFields');
const authBtn = document.getElementById('authBtn');
const modalTitle = document.getElementById('modalTitle');
const userInfo = document.getElementById('userInfo');
const usernameSpan = document.getElementById('currentUsername');
const logoutBtn = document.getElementById('logoutBtn');

let isLoginMode = true; // true: 登录模式, false: 注册模式
let authToken = localStorage.getItem('authToken') || null;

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
    
    // 检查用户是否已登录
    if (!authToken) {
        alert('请先登录后再使用 AI 润色功能');
        loginBtn.click();
        return;
    }
    
    try {
        // 显示润色中状态
        polishBtn.textContent = '润色中...';
        polishBtn.disabled = true;
        
        // 创建表单数据
        const formData = new FormData();
        formData.append('markdown_text', markdownText);
        
        // 发送请求到后端，携带 JWT Token
        const response = await fetch('http://localhost:8000/polish', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`
            },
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
        } else if (response.status === 401) {
            // Token 过期或无效
            alert('登录已过期，请重新登录');
            logout();
        } else {
            const errorData = await response.json();
            alert('润色失败: ' + (errorData.detail || '请稍后重试'));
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

// 认证功能相关代码

// 页面加载完成后检查登录状态
document.addEventListener('DOMContentLoaded', function() {
    checkAuthStatus();
});

// 检查用户认证状态
async function checkAuthStatus() {
    if (authToken) {
        try {
            const response = await fetch('http://localhost:8000/users/me', {
                headers: {
                    'Authorization': `Bearer ${authToken}`
                }
            });
            
            if (response.ok) {
                const userData = await response.json();
                showUserInfo(userData.username);
            } else {
                // Token 无效，清除
                logout();
            }
        } catch (error) {
            console.error('检查登录状态失败:', error);
            logout();
        }
    }
}

// 显示用户信息
function showUserInfo(username) {
    loginBtn.style.display = 'none';
    userInfo.style.display = 'flex';
    usernameSpan.textContent = username;
}

// 显示登录按钮
function showLoginButton() {
    loginBtn.style.display = 'block';
    userInfo.style.display = 'none';
}

// 登录/注册弹窗控制
loginBtn.addEventListener('click', function() {
    isLoginMode = true;
    switchToLoginMode();
    authModal.style.display = 'block';
});

closeModal.addEventListener('click', function() {
    authModal.style.display = 'none';
});

// 点击弹窗外部关闭弹窗
window.addEventListener('click', function(event) {
    if (event.target === authModal) {
        authModal.style.display = 'none';
    }
});

// 切换登录/注册模式
switchBtn.addEventListener('click', function() {
    isLoginMode = !isLoginMode;
    if (isLoginMode) {
        switchToLoginMode();
    } else {
        switchToRegisterMode();
    }
});

function switchToLoginMode() {
    modalTitle.textContent = '登录';
    authBtn.textContent = '登录';
    switchText.textContent = '还没有账号？';
    switchBtn.textContent = '注册';
    registerFields.style.display = 'none';
}

function switchToRegisterMode() {
    modalTitle.textContent = '注册';
    authBtn.textContent = '注册';
    switchText.textContent = '已有账号？';
    switchBtn.textContent = '登录';
    registerFields.style.display = 'block';
}

// 处理登录/注册表单提交
authForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const email = document.getElementById('registerEmail')?.value;
    
    if (isLoginMode) {
        await login(username, password);
    } else {
        await register(username, password, email);
    }
});

// 用户注册
async function register(username, password, email) {
    try {
        authBtn.textContent = '注册中...';
        authBtn.disabled = true;
        
        const response = await fetch('http://localhost:8000/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: username,
                password: password,
                email: email
            })
        });
        
        const result = await response.json();
        console.log('注册响应:', response);
        console.log('注册结果:', result);
        
        if (response.ok) {
            alert('注册成功！请登录');
            switchToLoginMode();
            // 清空表单
            authForm.reset();
        } else {
            // 显示详细的错误信息
            let errorMsg = '注册失败';
            if (result.detail) {
                errorMsg += ': ' + JSON.stringify(result.detail);
            }
            alert(errorMsg);
        }
    } catch (error) {
        console.error('注册错误:', error);
        alert('注册失败，请检查网络连接');
    } finally {
        authBtn.textContent = '注册';
        authBtn.disabled = false;
    }
}

// 用户登录
async function login(username, password) {
    try {
        authBtn.textContent = '登录中...';
        authBtn.disabled = true;
        
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);
        
        const response = await fetch('http://localhost:8000/token', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        console.log('登录响应:', response);
        console.log('登录结果:', result);
        
        if (response.ok) {
            // 保存 Token
            authToken = result.access_token;
            localStorage.setItem('authToken', authToken);
            
            // 更新界面
            showUserInfo(username);
            
            // 关闭弹窗
            authModal.style.display = 'none';
            
            alert('登录成功！');
        } else {
            // 显示详细的错误信息
            let errorMsg = '登录失败';
            if (result.detail) {
                errorMsg += ': ' + JSON.stringify(result.detail);
            }
            alert(errorMsg);
        }
    } catch (error) {
        console.error('登录错误:', error);
        alert('登录失败，请检查网络连接');
    } finally {
        authBtn.textContent = '登录';
        authBtn.disabled = false;
    }
}

// 退出登录
logoutBtn.addEventListener('click', function() {
    logout();
});

function logout() {
    authToken = null;
    localStorage.removeItem('authToken');
    showLoginButton();
    alert('已退出登录');
}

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
