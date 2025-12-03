# 项目部署注意事项

## 1. 静态文件服务配置

### 问题描述
当访问 `http://localhost:8000` 时，返回 `{"detail":"Not Found"}` 错误。

### 原因分析
FastAPI 应用默认不会自动提供静态文件服务。虽然后端 API 接口 (`/convert` 和 `/polish`) 可以正常工作，但前端静态文件 (HTML、CSS、JavaScript) 无法被访问。

### 解决方案
在 `backend/main.py` 中添加静态文件服务配置：

```python
# 配置静态文件服务
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# 配置根路径重定向到前端页面
@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")
```

### 代码说明
- `app.mount("/static", StaticFiles(directory="frontend"), name="static")`: 将 `/static` 路径映射到项目根目录下的 `frontend` 文件夹
- `RedirectResponse(url="/static/index.html")`: 将根路径 `/` 重定向到前端首页 `/static/index.html`

## 2. Docker 部署提示

### 构建和启动命令
```bash
cd "e:/vscode_file/myproject/md2word-web"
docker-compose up -d --build
```

### 环境变量配置
确保将 `.env.example` 复制为 `.env` 并正确配置：
- `OPENAI_API_KEY`: AI 润色功能需要的 API 密钥
- `OPENAI_BASE_URL`: API 服务地址（默认支持豆包 API）

## 3. 访问方式
- 应用访问地址：`http://localhost:8000`
## 4. 前端注册/登录功能问题

### 问题1：注册失败，请检查网络连接
- **原因分析**：前端请求使用相对路径（如 `/register`），当直接在浏览器中打开 `frontend/index.html` 文件时，浏览器会将其解析为本地文件路径（`file:///register`），而不是指向后端服务的 URL。
- **解决方案**：将所有 API 请求的相对路径改为完整的后端 URL，如 `http://localhost:8000/register`。

### 问题2：注册失败: [object Object]
- **原因分析**：页面中存在两个 `id="username"` 的元素，导致 JavaScript 在获取用户名输入值时返回错误的元素。
- **解决方案**：将页面右上角显示用户名的 span 元素 id 改为 `currentUsername`，并更新 JavaScript 中的引用。

### 问题3：错误信息不明确
- **原因分析**：前端错误处理不够完善，未能将后端返回的详细错误信息正确显示给用户。
- **解决方案**：改进错误处理逻辑，将后端返回的 JSON 错误信息转换为字符串后显示。

## 5. 建议优化点
1. 所有 API 请求使用统一的 baseURL 配置，避免重复书写完整 URL
2. 使用 `fetch` API 时增加超时处理
3. 在浏览器开发者工具中检查网络请求和控制台输出，有助于快速定位问题
- API 接口地址：`http://localhost:8000/convert` 和 `http://localhost:8000/polish`
