"""
FastAPI 主应用模块
包含所有 API 路由和中间件配置
"""
from fastapi import FastAPI, Form, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
from docx import Document
from docx.shared import Pt
import markdown
import tempfile
from openai import OpenAI

from backend.config import settings
from backend.database import get_db, init_db
from backend import models
from backend.utils import (
    get_password_hash,
    create_access_token,
    authenticate_user,
    get_current_user,
    get_current_active_user
)

# 创建 FastAPI 应用
app = FastAPI(title="Markdown2Docx-Web", version="1.0.0")

# 配置静态文件服务
app.mount("/static", StaticFiles(directory="frontend"), name="static")


# 配置根路径重定向到前端页面
@app.get("/")
async def root():
    """根路径重定向到前端页面"""
    return RedirectResponse(url="/static/index.html")


# 配置 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 初始化 OpenAI 客户端（兼容豆包 API）
client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL
)


# 启动事件：初始化数据库
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()


# ==================== Pydantic 模型 ====================

class UserCreate(BaseModel):
    """用户注册请求模型"""
    username: str
    email: str
    password: str


class UserResponse(BaseModel):
    """用户响应模型"""
    id: int
    username: str
    email: str
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    """令牌响应模型"""
    access_token: str
    token_type: str


# ==================== 认证相关路由 ====================

@app.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册接口
    
    Args:
        user: 用户注册信息
        db: 数据库会话
    
    Returns:
        UserResponse: 注册成功的用户信息
    """
    # 检查用户名是否已存在
    existing_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    existing_email = db.query(models.User).filter(
        models.User.email == user.email
    ).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建新用户
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@app.post("/token", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    用户登录接口，获取访问令牌
    
    Args:
        form_data: OAuth2 表单数据（用户名和密码）
        db: 数据库会话
    
    Returns:
        Token: 访问令牌
    """
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me", response_model=UserResponse)
async def read_users_me(
    current_user: models.User = Depends(get_current_active_user)
):
    """
    获取当前登录用户信息
    
    Args:
        current_user: 当前登录用户
    
    Returns:
        UserResponse: 用户信息
    """
    return current_user


# ==================== 文档转换相关路由 ====================

@app.post("/convert")
async def convert_markdown_to_docx(markdown_text: str = Form(...)):
    """
    将 Markdown 文本转换为带样式的 Word 文档
    
    Args:
        markdown_text: Markdown 文本内容
    
    Returns:
        FileResponse: Word 文档文件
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
    
    # 将 Markdown 转换为 HTML（用于后续扩展）
    html_content = markdown.markdown(markdown_text)
    
    # 简化处理：将 Markdown 转换为 Word 内容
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
async def polish_markdown(
    markdown_text: str = Form(...),
    current_user: models.User = Depends(get_current_user)
):
    """
    AI 润色 Markdown 文本（需要登录权限）
    
    Args:
        markdown_text: 待润色的 Markdown 文本
        current_user: 当前登录用户
    
    Returns:
        dict: 润色结果
    
    Raises:
        HTTPException: 用户未登录时抛出 401 错误
    """
    # 检查用户是否已登录
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录后再使用此功能",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # 调用 AI API 润色文本
        response = client.chat.completions.create(
            model=settings.AI_MODEL,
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
