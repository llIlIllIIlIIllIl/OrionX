#!/bin/bash

# OrionX 前端启动脚本
# Streamlit Frontend Startup Script

echo "================================"
echo "OrionX 前端服务启动脚本"
echo "================================"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: Python3 未安装"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "⚠️  虚拟环境不存在，正在创建..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "📦 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 检查依赖包..."
pip install -q -r requirements.txt

# 检查后端服务
echo "🔍 检查后端服务连接..."
if ! curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "⚠️  警告: 后端服务未运行"
    echo "💡 请先运行: ./start_backend.sh"
    echo ""
    read -p "是否继续启动前端? (y/N): " continue_start
    if [[ $continue_start != "y" && $continue_start != "Y" ]]; then
        exit 0
    fi
fi

# 启动前端服务
echo "🚀 启动 Streamlit 前端服务..."
echo "📍 访问地址: http://localhost:8501"
echo ""
echo "按 Ctrl+C 停止服务"
echo "================================"

# 启动 Streamlit
streamlit run streamlit_app/app.py --server.port 8501 --server.address 0.0.0.0

