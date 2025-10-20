#!/bin/bash
# OrionX 项目清理脚本
# 用于清理冗余的下载文件和临时数据

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=================================================="
echo "OrionX 项目清理脚本"
echo "=================================================="
echo "项目根目录: $PROJECT_ROOT"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 统计变量
DELETED_COUNT=0
FREED_SPACE=0

# 1. 清理 data/ofac/ 目录的重复下载文件
echo "${YELLOW}检查 data/ofac/ 目录...${NC}"
OFAC_DIR="$PROJECT_ROOT/data/ofac"

if [ -d "$OFAC_DIR" ]; then
    # 统计当前文件
    CURRENT_DIRS=$(find "$OFAC_DIR" -maxdepth 1 -type d -name "sdn_enhanced_*" | wc -l)
    CURRENT_ZIPS=$(find "$OFAC_DIR" -maxdepth 1 -type f -name "sdn_enhanced_*.zip" | wc -l)
    
    echo "  发现 $CURRENT_DIRS 个下载目录"
    echo "  发现 $CURRENT_ZIPS 个 ZIP 文件"
    
    if [ $CURRENT_DIRS -gt 1 ] || [ $CURRENT_ZIPS -gt 1 ]; then
        echo "${YELLOW}  建议: 保留最新1份，删除其他${NC}"
        read -p "  是否清理？(y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            # 保留最新的1个目录
            OLD_DIRS=$(ls -td "$OFAC_DIR"/sdn_enhanced_*/ 2>/dev/null | tail -n +2)
            for dir in $OLD_DIRS; do
                SIZE=$(du -sh "$dir" | cut -f1)
                echo "  删除: $dir ($SIZE)"
                rm -rf "$dir"
                DELETED_COUNT=$((DELETED_COUNT + 1))
            done
            
            # 保留最新的1个ZIP
            OLD_ZIPS=$(ls -t "$OFAC_DIR"/sdn_enhanced_*.zip 2>/dev/null | tail -n +2)
            for zip in $OLD_ZIPS; do
                SIZE=$(du -sh "$zip" | cut -f1)
                echo "  删除: $zip ($SIZE)"
                rm -f "$zip"
                DELETED_COUNT=$((DELETED_COUNT + 1))
            done
            
            echo "${GREEN}  ✅ 清理完成${NC}"
        else
            echo "  跳过清理"
        fi
    else
        echo "${GREEN}  ✅ 无需清理${NC}"
    fi
else
    echo "${YELLOW}  data/ofac/ 目录不存在，跳过${NC}"
fi

echo ""

# 2. 清理日志文件（保留最近7天）
echo "${YELLOW}检查日志文件...${NC}"
LOG_DIR="$PROJECT_ROOT/data/logs"

if [ -d "$LOG_DIR" ]; then
    OLD_LOGS=$(find "$LOG_DIR" -name "*.log" -type f -mtime +7 2>/dev/null)
    LOG_COUNT=$(echo "$OLD_LOGS" | grep -c . || echo "0")
    
    if [ $LOG_COUNT -gt 0 ]; then
        echo "  发现 $LOG_COUNT 个超过7天的日志文件"
        read -p "  是否删除？(y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "$OLD_LOGS" | while read log; do
                if [ -n "$log" ]; then
                    echo "  删除: $log"
                    rm -f "$log"
                    DELETED_COUNT=$((DELETED_COUNT + 1))
                fi
            done
            echo "${GREEN}  ✅ 清理完成${NC}"
        else
            echo "  跳过清理"
        fi
    else
        echo "${GREEN}  ✅ 无需清理${NC}"
    fi
else
    echo "${YELLOW}  data/logs/ 目录不存在，跳过${NC}"
fi

echo ""

# 3. 清理 Python 缓存
echo "${YELLOW}检查 Python 缓存...${NC}"
PYCACHE_COUNT=$(find "$PROJECT_ROOT" -type d -name "__pycache__" ! -path "*/venv/*" | wc -l)

if [ $PYCACHE_COUNT -gt 0 ]; then
    echo "  发现 $PYCACHE_COUNT 个 __pycache__ 目录"
    read -p "  是否删除？(y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        find "$PROJECT_ROOT" -type d -name "__pycache__" ! -path "*/venv/*" -exec rm -rf {} + 2>/dev/null || true
        echo "${GREEN}  ✅ 清理完成${NC}"
        DELETED_COUNT=$((DELETED_COUNT + PYCACHE_COUNT))
    else
        echo "  跳过清理"
    fi
else
    echo "${GREEN}  ✅ 无需清理${NC}"
fi

echo ""

# 4. 移动测试文件到正确位置
echo "${YELLOW}检查测试文件位置...${NC}"
if [ -f "$PROJECT_ROOT/test_download.py" ] || [ -f "$PROJECT_ROOT/test_import.py" ]; then
    echo "  发现根目录的测试文件"
    read -p "  是否移动到 tests/manual/？(y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        mkdir -p "$PROJECT_ROOT/tests/manual"
        [ -f "$PROJECT_ROOT/test_download.py" ] && mv "$PROJECT_ROOT/test_download.py" "$PROJECT_ROOT/tests/manual/"
        [ -f "$PROJECT_ROOT/test_import.py" ] && mv "$PROJECT_ROOT/test_import.py" "$PROJECT_ROOT/tests/manual/"
        echo "${GREEN}  ✅ 移动完成${NC}"
    else
        echo "  跳过移动"
    fi
else
    echo "${GREEN}  ✅ 测试文件位置正确${NC}"
fi

echo ""

# 5. 检查空目录
echo "${YELLOW}检查空目录...${NC}"
EMPTY_DIRS=$(find "$PROJECT_ROOT" -type d -empty ! -path "*/venv/*" ! -path "*/.git/*" 2>/dev/null)
EMPTY_COUNT=$(echo "$EMPTY_DIRS" | grep -c . || echo "0")

if [ $EMPTY_COUNT -gt 0 ]; then
    echo "  发现 $EMPTY_COUNT 个空目录"
    echo "$EMPTY_DIRS" | while read dir; do
        if [ -n "$dir" ]; then
            echo "    - $dir"
        fi
    done
    read -p "  是否添加 .gitkeep 保留这些目录？(y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "$EMPTY_DIRS" | while read dir; do
            if [ -n "$dir" ]; then
                touch "$dir/.gitkeep"
            fi
        done
        echo "${GREEN}  ✅ 已添加 .gitkeep${NC}"
    else
        echo "  跳过操作"
    fi
else
    echo "${GREEN}  ✅ 无空目录${NC}"
fi

echo ""
echo "=================================================="
echo "${GREEN}清理完成${NC}"
echo "  删除文件/目录数: $DELETED_COUNT"
echo "=================================================="
echo ""
echo "💡 提示:"
echo "  - 定期运行此脚本以保持项目整洁"
echo "  - 重要数据已被保留（最新的1份）"
echo "  - .gitignore 已配置，清理的文件不会被提交"
echo ""


