# AiTop100 图片AI处理工具 Docker镜像
FROM python:3.11-slim

# 设置维护者信息
LABEL maintainer="75271002@qq.com"
LABEL version="0.0.1"
LABEL description="AiTop100 AI-powered image processing tool with FastAPI and Gradio"

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 创建非root用户
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 复制requirements文件并安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录并设置权限
RUN mkdir -p logs generated_images pictures && \
    chown -R appuser:appuser /app

# 切换到非root用户
USER appuser

# 设置默认环境变量
ENV FASTAPI_PORT=8000 \
    GRADIO_PORT=7860 \
    HOST=0.0.0.0 \
    LOG_LEVEL=INFO \
    LOG_DIR=logs

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${FASTAPI_PORT}/health && curl -f http://localhost:${GRADIO_PORT}/ || exit 1

# 暴露端口
EXPOSE ${FASTAPI_PORT} ${GRADIO_PORT}

# 创建启动脚本
COPY --chown=appuser:appuser start_services.sh .
RUN chmod +x start_services.sh

# 启动命令
CMD ["./start_services.sh"]