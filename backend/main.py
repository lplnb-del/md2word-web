from fastapi import FastAPI, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml.ns import qn
import markdown
import os
import tempfile
from dotenv import load_dotenv
from openai import OpenAI

# 创建 FastAPI 应用
app = FastAPI()

# 配置静态文件服务
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# 配置根路径重定向到前端页面
@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")

# 配置 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有 HTTP 方法
    allow_headers=["*"],  # 允许所有 HTTP 头
)

# 加载环境变量
# 确保从当前脚本所在目录加载.env文件
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# 初始化 OpenAI 客户端（兼容豆包 API）
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://ark.cn-beijing.volces.com/api/coding/v3")
)


@app.post("/convert")
async def convert_markdown_to_docx(markdown_text: str = Form(...)):
    """
    将 Markdown 文本转换为带样式的 Word 文档
    """
    # 创建临时文件
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        tmp_filename = tmp.name
    
    # 创建 Word 文档
    doc = Document()
    
    # 设置默认字体
    for section in doc.sections:
        section.header.paragraphs[0].style.font.name = 'Microsoft YaHei UI'
        section.footer.paragraphs[0].style.font.name = 'Microsoft YaHei UI'
    
    # 将 Markdown 转换为 HTML
    html_content = markdown.markdown(markdown_text)
    
    # 简化处理：将 HTML 转换为 Word 内容（这里是基础版，后续可以扩展更复杂的样式）
    # 注意：python-docx 不支持直接导入 HTML，实际项目可能需要使用 python-docx2txt 或其他库
    
    # 暂时使用简单的文本处理方式
    lines = markdown_text.split('\n')
    
    for line in lines:
        line = line.strip()
        
        if not line:
            continue
            
        # 处理标题
        if line.startswith('#'):
            level = line.count('#')
            title_text = line.lstrip('#').strip()
            
            if level == 1:
                paragraph = doc.add_heading(title_text, level=1)
            elif level == 2:
                paragraph = doc.add_heading(title_text, level=2)
            elif level <= 6:
                paragraph = doc.add_heading(title_text, level=level)
                
            # 设置标题字体
            for run in paragraph.runs:
                run.font.name = 'Microsoft YaHei UI'
                run.font.size = Pt(24 - (level - 1) * 2)
        # 处理代码块
        elif line.startswith('```'):
            # 简单处理代码块开头
            continue
        # 处理列表
        elif line.startswith('- ') or line.startswith('* '):
            paragraph = doc.add_paragraph(line[2:], style='List Bullet')
        elif line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
            paragraph = doc.add_paragraph(line[3:], style='List Number')
        # 处理普通文本
        else:
            paragraph = doc.add_paragraph(line)
            
        # 设置普通文本字体
        for run in paragraph.runs:
            run.font.name = 'Microsoft YaHei UI'
            run.font.size = Pt(12)
    
    # 保存文档
    doc.save(tmp_filename)
    
    # 返回文件下载
    return FileResponse(
        path=tmp_filename,
        filename="output.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=output.docx"}
    )


@app.post("/polish")
async def polish_markdown(markdown_text: str = Form(...)):
    """
    AI 润色 Markdown 文本
    """
    try:
        # 调用 AI API 润色文本
        response = client.chat.completions.create(
            model=os.getenv("AI_MODEL", "doubao-seed-code-preview-latest"),
            messages=[
                {
                    "role": "system",
                    "content": "你是资深编辑。请润色用户的 Markdown 文本，修正错别字，优化语气，保持原 Markdown 格式不变。直接输出结果，不要啰嗦。"
                },
                {
                    "role": "user",
                    "content": markdown_text
                }
            ]
        )
        
        # 提取润色后的文本
        polished_text = response.choices[0].message.content
        
        return {
            "success": True,
            "polished_text": polished_text
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
