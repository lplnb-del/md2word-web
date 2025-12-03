# Markdown2Docx-Web

## 项目目标
创建一个支持实时预览的 Markdown 编辑器，并能导出为样式精美的 Word 文档。

## 核心功能
1. **界面**: 左右 50:50 分屏。左侧编辑，右侧实时 HTML 预览。
2. **交互**: 支持粘贴文本、拖拽 .md 文件导入。
3. **风格**: 深色模式 (Dark Mode)。
4. **后端**: 接收 Markdown 文本，转换为带样式的 .docx 文件并下载。
5. **AI 润色**: 一键润色 Markdown 文本，修正错别字，优化语气，保持格式不变。 [Done]
6. **用户系统**: 支持用户注册、登录，保护 AI 润色功能仅允许登录用户调用。

## 技术栈
- 前端: 原生 HTML/JS, marked.js (解析), Highlight.js (代码高亮).
- 后端: Python FastAPI, python-docx, SQLAlchemy, SQLite.
- 认证: OAuth2, JWT.