# 基于官方Python 3.11 slim镜像构建
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 复制requirements.txt到容器中
COPY requirements.txt .

# 使用清华源安装依赖
RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

# 复制backend和frontend目录到容器中
COPY backend ./backend
COPY frontend ./frontend

# 暴露8000端口
EXPOSE 8000

# 设置启动命令，使用uvicorn运行FastAPI应用
# 强制指定host为0.0.0.0确保外部可访问，端口为8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
