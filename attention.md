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
- API 接口地址：`http://localhost:8000/convert` 和 `http://localhost:8000/polish`
