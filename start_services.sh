#!/bin/bash

# AiTop100 服务启动脚本
# 同时启动 FastAPI 服务器和 Gradio 前端

set -e

echo "🚀 Starting AiTop100 Image Processing Services..."
echo "================================================"

# 创建日志目录
mkdir -p logs generated_images

# 检查环境变量
if [ -z "$AITOP100_TOKEN" ]; then
    echo "⚠️  Warning: AITOP100_TOKEN not set. Please configure it in .env file or environment variables."
fi

echo "📍 FastAPI Server will run on: http://0.0.0.0:${FASTAPI_PORT:-8000}"
echo "📍 Gradio Frontend will run on: http://0.0.0.0:${GRADIO_PORT:-7860}"
echo ""

# 启动 FastAPI 服务器 (后台运行)
echo "🔧 Starting FastAPI Server..."
python fastapi_nano_banana_server.py &
FASTAPI_PID=$!

# 等待FastAPI启动
sleep 5

# 检查FastAPI是否成功启动
if ! curl -f http://localhost:${FASTAPI_PORT:-8000}/health > /dev/null 2>&1; then
    echo "❌ FastAPI server failed to start"
    kill $FASTAPI_PID 2>/dev/null || true
    exit 1
fi

echo "✅ FastAPI Server started successfully (PID: $FASTAPI_PID)"

# 启动 Gradio 前端 (前台运行)
echo "🎨 Starting Gradio Frontend..."
python app.py &
GRADIO_PID=$!

echo "✅ Gradio Frontend started successfully (PID: $GRADIO_PID)"
echo ""
echo "🎉 All services are now running!"
echo "================================================"
echo "📱 Access the web interface at: http://localhost:${GRADIO_PORT:-7860}"
echo "🔗 API documentation at: http://localhost:${FASTAPI_PORT:-8000}/docs"
echo ""

# 定义清理函数
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $FASTAPI_PID $GRADIO_PID 2>/dev/null || true
    wait $FASTAPI_PID $GRADIO_PID 2>/dev/null || true
    echo "✅ Services stopped successfully"
    exit 0
}

# 注册信号处理
trap cleanup SIGTERM SIGINT

# 等待进程结束
wait $GRADIO_PID