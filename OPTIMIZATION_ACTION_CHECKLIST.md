# OrionX 优化行动清单

> **快速参考**: 基于 [全面审查报告](docs/COMPREHENSIVE_REVIEW_AND_OPTIMIZATION_REPORT_2025-10-16.md) 的即时行动清单

---

## 🚨 立即行动 (本周内完成)

### ✅ 任务1: 清理数据文件冗余 (2小时)
**当前状态**: data/ofac/ 目录占用 1.0GB，包含10个重复下载  
**目标**: 减少到 <200MB，只保留最新1个下载

```bash
cd /Users/llIlIlIll/workspace/orionx

# 1. 备份当前数据（可选）
tar -czf data_backup_$(date +%Y%m%d).tar.gz data/ofac/

# 2. 保留最新文件，删除旧文件
cd data/ofac
ls -t | tail -n +3 | xargs rm -rf

# 3. 验证
du -sh .  # 应该 <200MB
ls -l | wc -l  # 应该 <=2
```

**代码修改**: 在 `src/modules/ofac_downloader.py` 中添加:
```python
import shutil

def clean_old_downloads(self, keep_latest: int = 1):
    """
    清理旧的下载文件，保留最新的N个
    
    Args:
        keep_latest: 保留最新的文件数量
    """
    logger.info(f"开始清理旧文件，保留最新 {keep_latest} 个")
    
    # 获取所有下载目录（按时间排序）
    download_dirs = sorted(
        [d for d in self.data_dir.iterdir() if d.is_dir()],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )
    
    # 删除旧目录
    for old_dir in download_dirs[keep_latest:]:
        logger.info(f"删除旧目录: {old_dir}")
        shutil.rmtree(old_dir)
    
    # 删除对应的 zip 文件
    zip_files = sorted(
        [f for f in self.data_dir.glob("*.zip")],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )
    
    for old_zip in zip_files[keep_latest:]:
        logger.info(f"删除旧压缩包: {old_zip}")
        old_zip.unlink()
    
    logger.info("✅ 清理完成")

# 在 download_and_extract() 方法开始时调用
def download_and_extract(self, source_url: str, extract: bool = True) -> Dict:
    """下载并解压 OFAC 数据"""
    # 先清理旧文件
    self.clean_old_downloads(keep_latest=1)
    
    # ... 原有下载逻辑
```

---

### ✅ 任务2: 修复 SQL 注入风险 (3小时)
**当前状态**: 发现3个文件存在 SQL 拼接  
**目标**: 消除所有 SQL 注入风险

**文件清单**:
- [ ] `backend/services/ofac_service.py` (2处)
- [ ] `backend/services/sdn_service.py`
- [ ] `backend/services/screening_service.py`

**修复模板** (以 ofac_service.py 为例):
```python
# ❌ 修复前 (有风险)
where_sql = (" WHERE " + " AND ".join(wheres)) if wheres else ""
cur.execute(f"SELECT COUNT(*) FROM ofac_sdn_overview v{where_sql}", tuple(params))

# ✅ 修复后 (安全)
where_clauses = []
params = []

if keyword:
    where_clauses.append("LOWER(full_name) LIKE LOWER(%s)")
    params.append(f"%{keyword}%")

if sdn_type:
    where_clauses.append("sdn_type = %s")
    params.append(sdn_type)

# 使用字符串拼接构建完整SQL（参数仍然使用 %s 占位符）
base_sql = "SELECT COUNT(*) FROM ofac_sdn_overview v"
if where_clauses:
    base_sql += " WHERE " + " AND ".join(where_clauses)

cur.execute(base_sql, tuple(params))
```

---

### ✅ 任务3: 建立测试框架 (4小时)
**当前状态**: 测试覆盖率 0%  
**目标**: 建立基础测试框架，编写首批测试

**步骤清单**:
```bash
# 1. 启用测试依赖
vim requirements.txt
# 取消以下注释:
# pytest==7.4.0
# pytest-cov==4.1.0
# pytest-mock==3.11.1

# 2. 安装依赖
source venv/bin/activate
pip install pytest pytest-cov pytest-mock

# 3. 创建测试目录结构
mkdir -p tests/{unit/{backend/{services,routers},src/modules},integration,manual}

# 4. 移动现有测试文件
mv test_download.py tests/manual/
mv test_import.py tests/manual/
mv scripts/test_party_search_api.py tests/manual/

# 5. 创建 pytest 配置
cat > tests/conftest.py << 'EOF'
"""
Pytest 配置和共享 fixtures
"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def db_manager():
    """数据库管理器 fixture"""
    from backend.database.connection import db_manager
    return db_manager

@pytest.fixture
def api_client():
    """API 客户端 fixture"""
    from fastapi.testclient import TestClient
    from backend.main import app
    return TestClient(app)
EOF

# 6. 创建第一个测试文件
cat > tests/unit/backend/database/test_connection.py << 'EOF'
"""
数据库连接测试
"""
import pytest
from backend.database.connection import db_manager

def test_health_check():
    """测试数据库健康检查"""
    assert db_manager.health_check() is True

def test_get_cursor():
    """测试游标获取"""
    with db_manager.get_cursor() as cur:
        cur.execute("SELECT 1 as test")
        result = cur.fetchone()
        assert result is not None
        # RealDictCursor 返回字典
        if isinstance(result, dict):
            assert result['test'] == 1
        else:
            assert result[0] == 1

def test_execute_query():
    """测试便捷查询方法"""
    result = db_manager.execute_query("SELECT 1 as test", fetch='one')
    assert result is not None
EOF

# 7. 创建 pytest 配置文件
cat > pytest.ini << 'EOF'
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --strict-markers
    --tb=short
    --cov=backend
    --cov=src
    --cov-report=html
    --cov-report=term-missing
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow running tests
EOF

# 8. 运行测试
pytest tests/ -v
```

**第一批测试清单**:
- [ ] `tests/unit/backend/database/test_connection.py` - 数据库连接
- [ ] `tests/unit/backend/services/test_ofac_service.py` - OFAC 服务
- [ ] `tests/integration/test_health_endpoint.py` - 健康检查端点

---

## 📅 本周末前 (2周内完成)

### ✅ 任务4: 修复文件组织问题 (1小时)

```bash
cd /Users/llIlIlIll/workspace/orionx

# 1. 删除空目录
rm -rf streamlit_app/components

# 2. 检查前端页面功能是否重复
# 如果 ofac_download_api.py 与 02_🧰_导入与审计.py 功能重复
rm streamlit_app/pages/ofac_download_api.py
rm streamlit_app/pages/screening_api.py

# 或者如果功能不同，重命名
mv streamlit_app/pages/ofac_download_api.py streamlit_app/pages/05_📥_数据下载.py
mv streamlit_app/pages/screening_api.py streamlit_app/pages/06_🎯_名单筛查.py
```

---

### ✅ 任务5: 修复 Python 版本兼容性 (30分钟)

**文件**: `backend/core/config.py`

```python
# ❌ 修复前 (需要 Python 3.10+)
cors_origins: list[str] = ["http://localhost:8501"]
cors_methods: list[str] = ["*"]
cors_headers: list[str] = ["*"]

# ✅ 修复后 (兼容 Python 3.9+)
from typing import List

cors_origins: List[str] = ["http://localhost:8501"]
cors_methods: List[str] = ["*"]
cors_headers: List[str] = ["*"]
```

---

### ✅ 任务6: 完善 API 文档 (3小时)

为所有 API 端点添加详细的文档字符串。

**示例** (`backend/routers/ofac.py`):
```python
@router.post(
    "/import/run",
    summary="触发OFAC导入工作流",
    description="执行完整的OFAC数据导入流程"
)
async def run_ofac_import():
    """
    触发完整的 OFAC 数据导入工作流
    
    执行步骤:
    1. 清空现有数据（可选）
    2. 下载最新OFAC数据
    3. XSD架构验证
    4. XML解析
    5. 数据入库
    6. 生成审计报告
    
    Returns:
        ResponseModel: {
            "status": "success/error",
            "data": {
                "download": {...},
                "parse": {...},
                "load": {...}
            },
            "message": "提示信息"
        }
    
    Raises:
        HTTPException: 500 - 导入过程失败
    
    Example:
        ```python
        response = await client.post("/api/v1/ofac/import/run")
        ```
    """
    try:
        from src.modules.ofac_workflow import OFACWorkflow
        wf = OFACWorkflow()
        result = wf.run_full_workflow(validate_xsd=True)
        return {"status": "success", "data": result}
    except Exception as e:
        logger.error(f"运行导入工作流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

**需要完善的端点**:
- [ ] `/ofac/import/run`
- [ ] `/ofac/download`
- [ ] `/ofac/overview`
- [ ] `/ofac/parties/search`
- [ ] `/screening/run`

---

### ✅ 任务7: 添加类型提示 (4小时)

为所有缺少类型提示的函数添加类型标注。

**重点文件**:
- [ ] `src/modules/ofac_loader_pg.py` - 所有辅助方法
- [ ] `backend/services/*.py` - 私有方法
- [ ] `src/modules/ofac_parser_*.py` - 辅助解析函数

**示例**:
```python
# ❌ 修复前
def _parse_address(self, address):
    """解析地址"""
    return {
        'street': address.get('street'),
        'city': address.get('city')
    }

# ✅ 修复后
from typing import Dict, Any, Optional

def _parse_address(self, address: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """
    解析地址
    
    Args:
        address: 地址原始数据
    
    Returns:
        解析后的地址字典，如果解析失败返回 None
    """
    if not address:
        return None
    
    return {
        'street': address.get('street'),
        'city': address.get('city')
    }
```

---

## 📊 进度跟踪

### 优先级1任务 (本周内)
- [ ] 任务1: 清理数据文件冗余 (2h)
- [ ] 任务2: 修复 SQL 注入风险 (3h)
- [ ] 任务3: 建立测试框架 (4h)

**预计总时间**: 9小时

### 优先级2任务 (两周内)
- [ ] 任务4: 修复文件组织问题 (1h)
- [ ] 任务5: 修复 Python 版本兼容性 (0.5h)
- [ ] 任务6: 完善 API 文档 (3h)
- [ ] 任务7: 添加类型提示 (4h)

**预计总时间**: 8.5小时

### 总计
**17.5 小时** (约 2-3 个工作日)

---

## ✅ 完成验证

### 任务1验证
```bash
# 数据文件大小
du -sh data/ofac/  # 期望: <200MB

# 文件数量
ls -l data/ofac/ | wc -l  # 期望: <=2
```

### 任务2验证
```bash
# SQL 注入检查
grep -r "execute(f\"" backend/services/  # 期望: 无结果
grep -r 'execute(f"' backend/services/  # 期望: 无结果
```

### 任务3验证
```bash
# 运行测试
pytest tests/ -v  # 期望: 所有测试通过

# 检查覆盖率
pytest tests/ --cov=backend --cov=src --cov-report=term
# 期望: 覆盖率 > 0%
```

### 任务4验证
```bash
# 检查空目录
find . -type d -empty  # 期望: 无结果（或添加了 .gitkeep）

# 检查页面命名
ls streamlit_app/pages/  # 期望: 都符合 NN_emoji_名称.py 格式
```

### 任务5验证
```bash
# 检查 Python 3.10+ 语法
grep -r "list\[" backend/  # 期望: 无结果
grep -r "dict\[" backend/  # 期望: 无结果
```

### 任务6验证
- 访问 http://localhost:8000/docs
- 检查所有端点是否有完整文档

### 任务7验证
```bash
# 使用 mypy 检查类型
mypy backend/ src/
# 期望: 无类型错误
```

---

## 📞 遇到问题？

如果在执行过程中遇到问题，请参考:
- [全面审查报告](docs/COMPREHENSIVE_REVIEW_AND_OPTIMIZATION_REPORT_2025-10-16.md) - 详细分析
- [最佳实践检查清单](..cursor/rules/best-practices-checklist.mdc) - 规范参考
- 相关开发规范文档

---

**创建时间**: 2025-10-16  
**最后更新**: 2025-10-16  
**状态**: 待执行


