#!/bin/bash

# OrionX 系统停止脚本
# System Stop Script

echo "========================================="
echo "  停止 OrionX 系统"
echo "========================================="

# 停止后端
if [ -f "logs/backend.pid" ]; then
    BACKEND_PID=$(cat logs/backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        echo "🛑 停止后端服务 (PID: $BACKEND_PID)..."
        kill $BACKEND_PID
        rm logs/backend.pid
        echo "✅ 后端服务已停止"
    else
        echo "⚠️  后端服务未运行"
        rm logs/backend.pid
    fi
else
    echo "⚠️  未找到后端PID文件"
fi

# 停止前端
if [ -f "logs/frontend.pid" ]; then
    FRONTEND_PID=$(cat logs/frontend.pid)
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        echo "🛑 停止前端服务 (PID: $FRONTEND_PID)..."
        kill $FRONTEND_PID
        rm logs/frontend.pid
        echo "✅ 前端服务已停止"
    else
        echo "⚠️  前端服务未运行"
        rm logs/frontend.pid
    fi
else
    echo "⚠️  未找到前端PID文件"
fi

# 额外清理：杀死所有相关进程
echo ""
echo "🔍 清理残留进程..."
pkill -f "uvicorn backend.main" 2>/dev/null && echo "   - 清理了 uvicorn 进程"
pkill -f "streamlit run" 2>/dev/null && echo "   - 清理了 streamlit 进程"

echo ""
echo "========================================="
echo "✅ OrionX 系统已停止"
echo "========================================="

