#!/bin/bash
# OFAC 每日自动导入启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=================================================="
echo "OFAC 每日自动导入"
echo "=================================================="
echo "项目根目录: $PROJECT_ROOT"
echo "开始时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

cd "$PROJECT_ROOT"

# 激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ 虚拟环境已激活"
else
    echo "❌ 虚拟环境不存在: venv/bin/activate"
    exit 1
fi

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "⚠️  警告: .env 文件不存在"
fi

# 执行导入脚本
echo ""
echo "开始执行导入..."
python3 scripts/daily_ofac_import.py

EXIT_CODE=$?

echo ""
echo "=================================================="
if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ 导入完成"
else
    echo "❌ 导入失败 (退出码: $EXIT_CODE)"
fi
echo "结束时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "=================================================="

exit $EXIT_CODE

