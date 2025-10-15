#!/bin/bash

# OrionX 后端启动脚本
# FastAPI Backend Startup Script

echo "================================"
echo "OrionX 后端服务启动脚本"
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

# 检查数据库连接
echo "🔍 检查数据库配置..."
if [ ! -f ".env" ]; then
    echo "⚠️  .env 文件不存在，使用默认配置"
    echo "💡 提示: 复制 env.example 为 .env 并配置数据库连接"
fi

# 初始化数据库（可选）
read -p "是否初始化数据库? (y/N): " init_db
if [[ $init_db == "y" || $init_db == "Y" ]]; then
    echo "🗄️  初始化数据库..."
    python database/init_db.py
fi

# 启动后端服务
echo "🚀 启动 FastAPI 后端服务..."
echo "📍 访问地址: http://localhost:8000"
echo "📚 API 文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo "================================"

# 启动 uvicorn
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

