"""
数据库模型定义模块
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    """
    用户模型
    存储用户基本信息和认证数据
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, comment="用户ID")
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    email = Column(String(100), unique=True, index=True, nullable=False, comment="邮箱")
    hashed_password = Column(String(255), nullable=False, comment="哈希密码")
    is_active = Column(Boolean, default=True, comment="是否激活")
    is_superuser = Column(Boolean, default=False, comment="是否超级用户")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")


class Document(Base):
    """
    文档模型
    存储用户创建的 Markdown 文档
    """
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True, comment="文档ID")
    user_id = Column(Integer, index=True, nullable=False, comment="所属用户ID")
    title = Column(String(200), nullable=False, default="未命名文档", comment="文档标题")
    content = Column(Text, nullable=True, comment="Markdown 内容")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")