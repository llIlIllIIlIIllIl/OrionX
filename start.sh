#!/bin/bash

# OrionX 完整系统启动脚本
# Complete System Startup Script

echo "========================================="
echo "  OrionX 反洗钱合规管理系统"
echo "  OrionX AML Compliance System"
echo "========================================="

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: Python3 未安装"
    exit 1
fi

# 检查PostgreSQL
if ! command -v psql &> /dev/null; then
    echo "⚠️  警告: PostgreSQL 客户端未安装"
    echo "💡 请确保 PostgreSQL 服务已启动"
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "📦 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖包..."
pip install -q -r requirements.txt

# 检查配置文件
if [ ! -f ".env" ]; then
    echo "⚠️  .env 文件不存在"
    echo "💡 请复制 env.example 为 .env 并配置"
    read -p "是否使用默认配置继续? (y/N): " use_default
    if [[ $use_default != "y" && $use_default != "Y" ]]; then
        exit 0
    fi
fi

# 数据库初始化选项
read -p "🗄️  是否初始化数据库? (y/N): " init_db
if [[ $init_db == "y" || $init_db == "Y" ]]; then
    echo "初始化数据库..."
    python database/init_db.py
    if [ $? -ne 0 ]; then
        echo "❌ 数据库初始化失败"
        exit 1
    fi
fi

echo ""
echo "========================================="
echo "启动服务..."
echo "========================================="

# 后台启动后端
echo "🚀 启动后端服务 (FastAPI)..."
nohup python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "   后端PID: $BACKEND_PID"
echo "   日志文件: logs/backend.log"

# 等待后端启动
echo "⏳ 等待后端服务启动..."
sleep 3

# 检查后端是否启动成功
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "✅ 后端服务已启动"
else
    echo "❌ 后端服务启动失败，请查看日志"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端
echo ""
echo "🚀 启动前端服务 (Streamlit)..."
nohup streamlit run streamlit_app/app.py --server.port 8501 --server.address 0.0.0.0 > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   前端PID: $FRONTEND_PID"
echo "   日志文件: logs/frontend.log"

# 保存PID
echo $BACKEND_PID > logs/backend.pid
echo $FRONTEND_PID > logs/frontend.pid

echo ""
echo "========================================="
echo "✅ OrionX 系统启动成功！"
echo "========================================="
echo ""
echo "📍 访问地址:"
echo "   - 前端 (Streamlit): http://localhost:8501"
echo "   - 后端 (FastAPI):   http://localhost:8000"
echo "   - API 文档:         http://localhost:8000/docs"
echo ""
echo "📝 日志位置:"
echo "   - 后端日志: logs/backend.log"
echo "   - 前端日志: logs/frontend.log"
echo ""
echo "🛑 停止服务: ./stop.sh"
echo "========================================="

