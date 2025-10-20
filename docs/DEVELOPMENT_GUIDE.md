# OrionX 开发指南

> 👨‍💻 **OrionX 反洗钱合规管理系统开发完整指南**  
> 🛠️ **从环境搭建到代码提交的完整开发流程**

---

## 📋 目录

- [开发环境](#开发环境)
- [项目结构](#项目结构)
- [代码规范](#代码规范)
- [开发流程](#开发流程)
- [测试指南](#测试指南)
- [调试技巧](#调试技巧)
- [性能优化](#性能优化)
- [部署流程](#部署流程)

---

## 🖥️ 开发环境

### 环境要求
- **Python**: 3.11+
- **PostgreSQL**: 13+
- **Redis**: 6.0+
- **Node.js**: 16+ (可选)
- **Git**: 2.30+

### 环境搭建

#### 1. 克隆项目
```bash
git clone https://github.com/your-org/orionx.git
cd orionx
```

#### 2. 创建虚拟环境
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate     # Windows
```

#### 3. 安装依赖
```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装开发依赖
pip install -r requirements-dev.txt
```

#### 4. 配置环境变量
```bash
# 复制环境变量模板
cp env.example .env

# 编辑环境变量
nano .env
```

#### 5. 初始化数据库
```bash
# 创建数据库
createdb orionx

# 运行数据库初始化
python database/init_db.py
```

#### 6. 启动服务
```bash
# 启动后端
python -m uvicorn backend.main:app --reload --port 8000

# 启动前端（新终端）
streamlit run streamlit_app/app.py --server.port 8501
```

---

## 📁 项目结构

### 目录结构
```
orionx/
├── backend/                    # FastAPI 后端
│   ├── main.py                # 应用入口
│   ├── core/                  # 核心模块
│   │   ├── config.py          # 配置管理
│   │   ├── auth.py            # 认证授权
│   │   ├── cache.py           # 缓存管理
│   │   ├── exceptions.py       # 异常定义
│   │   └── error_handler.py   # 错误处理
│   ├── database/              # 数据库模块
│   │   └── connection.py       # 连接管理
│   ├── models/                # 数据模型
│   │   └── schemas.py         # Pydantic模型
│   ├── routers/               # API路由
│   │   ├── ofac.py           # OFAC API
│   │   ├── screening.py      # 筛查 API
│   │   ├── auth.py           # 认证 API
│   │   ├── audit.py          # 审计 API
│   │   ├── performance.py    # 性能 API
│   │   ├── backup.py         # 备份 API
│   │   └── cache.py          # 缓存 API
│   └── services/             # 业务逻辑
│       ├── ofac_service.py   # OFAC服务
│       ├── screening_service.py # 筛查服务
│       ├── audit_service.py  # 审计服务
│       └── performance_service.py # 性能服务
├── streamlit_app/             # Streamlit 前端
│   ├── app.py                # 主应用
│   ├── pages/                # 页面组件
│   │   ├── 01_📊_数据概览.py
│   │   ├── 02_🧰_导入与审计.py
│   │   ├── 03_🔍_实体搜索.py
│   │   ├── 04_🔍_制裁筛查.py
│   │   ├── 05_📊_50%规则检查.py
│   │   ├── 06_📈_性能监控.py
│   │   ├── 07_💾_数据备份.py
│   │   └── 08_📋_审计日志.py
│   └── utils/               # 工具模块
│       └── api_client.py      # API客户端
├── src/                       # 核心业务模块
│   └── modules/              # 功能模块
│       ├── ofac_parser_enhanced.py # OFAC解析器
│       ├── screening_engine.py     # 筛查引擎
│       ├── fifty_percent_rule.py   # 50%规则
│       ├── batch_screening.py      # 批量筛查
│       └── backup_service.py       # 备份服务
├── database/                  # 数据库相关
│   ├── schema_new.sql        # 数据库架构
│   └── init_db.py            # 初始化脚本
├── tests/                     # 测试
│   ├── unit/                 # 单元测试
│   ├── integration/          # 集成测试
│   └── manual/               # 手动测试
├── docs/                      # 文档
├── config/                    # 配置文件
│   └── config.yaml           # 主配置
├── scripts/                   # 脚本
├── data/                      # 数据目录
├── logs/                      # 日志目录
└── requirements.txt           # 依赖文件
```

### 核心文件说明

#### 后端核心文件
- **`backend/main.py`** - FastAPI应用入口，路由注册
- **`backend/core/config.py`** - 配置管理，环境变量处理
- **`backend/database/connection.py`** - 数据库连接池管理
- **`backend/models/schemas.py`** - Pydantic数据模型定义

#### 前端核心文件
- **`streamlit_app/app.py`** - Streamlit主应用
- **`streamlit_app/utils/api_client.py`** - API客户端封装

#### 业务模块文件
- **`src/modules/ofac_parser_enhanced.py`** - OFAC数据解析
- **`src/modules/screening_engine.py`** - 筛查引擎
- **`src/modules/fifty_percent_rule.py`** - 50%规则检查
- **`src/modules/batch_screening.py`** - 批量筛查

---

## 📝 代码规范

### Python代码规范

#### 1. 类型提示
```python
# ✅ 正确：使用类型提示
from typing import Optional, List, Dict, Any
from datetime import datetime

def process_data(
    data: List[Dict[str, Any]], 
    config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """处理数据"""
    pass

# ❌ 错误：缺少类型提示
def process_data(data, config=None):
    pass
```

#### 2. 文档字符串
```python
# ✅ 正确：使用JSDoc风格
def screen_name(
    name: str,
    additional_info: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    执行姓名筛查
    
    Args:
        name: 要筛查的姓名
        additional_info: 附加信息（出生日期、国籍等）
        
    Returns:
        Dict: 筛查结果，包含匹配记录和风险等级
        
    Raises:
        ValidationException: 当输入数据无效时
        DatabaseException: 当数据库操作失败时
    """
    pass
```

#### 3. 错误处理
```python
# ✅ 正确：明确的错误处理
try:
    result = await service.process_data(data)
    return {"status": "success", "data": result}
except ValidationException as e:
    logger.warning(f"数据验证失败: {e}")
    raise HTTPException(status_code=400, detail=str(e))
except DatabaseException as e:
    logger.error(f"数据库操作失败: {e}")
    raise HTTPException(status_code=500, detail="内部服务器错误")
except Exception as e:
    logger.error(f"未知错误: {e}")
    raise HTTPException(status_code=500, detail="内部服务器错误")
```

#### 4. 数据库操作
```python
# ✅ 正确：使用with语句管理连接
def get_user_data(user_id: str) -> Optional[Dict[str, Any]]:
    """获取用户数据"""
    try:
        with db_manager.get_cursor() as cur:
            cur.execute("""
                SELECT id, username, email, created_at 
                FROM users 
                WHERE id = %s
            """, (user_id,))
            result = cur.fetchone()
            return dict(result) if result else None
    except Exception as e:
        logger.error(f"获取用户数据失败: {e}")
        raise DatabaseException(f"获取用户数据失败: {e}")

# ❌ 错误：手动管理连接
def get_user_data(user_id: str):
    cur = db_manager.get_cursor()
    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    result = cur.fetchone()
    cur.close()  # 容易遗漏
    return result
```

#### 5. 日志使用
```python
# ✅ 正确：使用loguru
from loguru import logger

logger.info("开始处理数据: {}", data_id)
logger.warning("数据验证警告: {}", warning_message)
logger.error("处理失败: {}", error_message)
logger.debug("调试信息: {}", debug_data)

# ❌ 错误：使用print
print("开始处理数据:", data_id)
```

### API开发规范

#### 1. 路由定义
```python
# ✅ 正确：完整的路由定义
@router.post(
    "/screening/check",
    response_model=ScreeningResponse,
    summary="执行制裁筛查",
    description="对指定姓名执行制裁名单筛查，支持多种匹配算法"
)
async def screen_name(
    request: ScreeningRequest,
    current_user: User = Depends(get_current_user)
):
    """
    执行制裁筛查
    
    - **name**: 要筛查的姓名
    - **additional_info**: 附加信息（可选）
    - **screening_config**: 筛查配置（可选）
    
    Returns:
        ScreeningResponse: 筛查结果
    """
    pass
```

#### 2. 数据模型
```python
# ✅ 正确：完整的Pydantic模型
class ScreeningRequest(BaseModel):
    """筛查请求模型"""
    name: str = Field(..., description="要筛查的姓名", min_length=1, max_length=255)
    additional_info: Optional[Dict[str, Any]] = Field(None, description="附加信息")
    screening_config: Optional[ScreeningConfig] = Field(None, description="筛查配置")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "JOHN SMITH",
                "additional_info": {
                    "date_of_birth": "1980-01-01",
                    "nationality": "US"
                }
            }
        }
    )

class ScreeningResponse(BaseModel):
    """筛查响应模型"""
    status: str = Field(..., description="响应状态")
    data: ScreeningResult = Field(..., description="筛查结果")
    message: str = Field("", description="响应消息")
```

### 前端开发规范

#### 1. Streamlit页面结构
```python
# ✅ 正确：页面结构
import streamlit as st
from streamlit_app.utils.api_client import api_client

def main():
    """主页面函数"""
    st.set_page_config(
        page_title="制裁筛查",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 制裁筛查")
    
    # 页面内容
    render_screening_form()
    render_results()

def render_screening_form():
    """渲染筛查表单"""
    with st.form("screening_form"):
        name = st.text_input("姓名", placeholder="请输入要筛查的姓名")
        additional_info = st.text_area("附加信息", placeholder="出生日期、国籍等")
        
        if st.form_submit_button("开始筛查"):
            if name:
                perform_screening(name, additional_info)
            else:
                st.error("请输入姓名")

def perform_screening(name: str, additional_info: str):
    """执行筛查"""
    try:
        with st.spinner("正在筛查..."):
            result = api_client.screen_name(name, additional_info)
            st.success("筛查完成")
            st.json(result)
    except Exception as e:
        st.error(f"筛查失败: {e}")
```

#### 2. API客户端使用
```python
# ✅ 正确：使用API客户端
from streamlit_app.utils.api_client import api_client

try:
    result = api_client.screen_name(name, additional_info)
    st.success("筛查完成")
    st.json(result)
except Exception as e:
    st.error(f"操作失败: {e}")

# ❌ 错误：直接使用requests
import requests
response = requests.post('http://localhost:8000/api/v1/screening/check')
```

---

## 🔄 开发流程

### 1. 功能开发流程

#### 步骤1：需求分析
```bash
# 1. 创建功能分支
git checkout -b feature/new-feature

# 2. 分析需求
# - 功能描述
# - 输入输出
# - 业务逻辑
# - 异常处理
```

#### 步骤2：设计实现
```bash
# 1. 设计API接口
# - 请求参数
# - 响应格式
# - 错误处理

# 2. 设计数据库
# - 数据模型
# - 索引设计
# - 约束条件

# 3. 设计业务逻辑
# - 核心算法
# - 异常处理
# - 性能优化
```

#### 步骤3：代码实现
```bash
# 1. 实现后端API
# - 数据模型
# - 业务逻辑
# - API端点

# 2. 实现前端界面
# - 用户界面
# - 交互逻辑
# - 错误处理

# 3. 编写测试
# - 单元测试
# - 集成测试
# - 手动测试
```

#### 步骤4：测试验证
```bash
# 1. 运行测试
pytest tests/ -v --cov=backend --cov=src

# 2. 手动测试
# - 功能测试
# - 性能测试
# - 安全测试

# 3. 代码审查
# - 代码质量
# - 性能优化
# - 安全检查
```

#### 步骤5：部署发布
```bash
# 1. 合并代码
git checkout main
git merge feature/new-feature

# 2. 部署测试
# - 测试环境部署
# - 功能验证
# - 性能测试

# 3. 生产发布
# - 生产环境部署
# - 监控告警
# - 用户通知
```

### 2. 代码提交规范

#### 提交信息格式
```bash
# 格式：<类型>(<范围>): <描述>
# 类型：feat, fix, docs, style, refactor, test, chore
# 范围：模块名或文件名
# 描述：简洁明了的描述

# 示例：
git commit -m "feat(screening): 添加批量筛查功能"
git commit -m "fix(auth): 修复JWT令牌过期问题"
git commit -m "docs(api): 更新API文档"
git commit -m "test(screening): 添加筛查功能测试"
```

#### 提交前检查
```bash
# 1. 代码格式化
black backend/ src/ streamlit_app/
isort backend/ src/ streamlit_app/

# 2. 代码检查
flake8 backend/ src/ streamlit_app/
mypy backend/ src/

# 3. 运行测试
pytest tests/ -v

# 4. 检查覆盖率
pytest tests/ --cov=backend --cov=src --cov-report=html
```

---

## 🧪 测试指南

### 测试框架
```bash
# 安装测试依赖
pip install pytest pytest-cov pytest-asyncio httpx

# 运行测试
pytest tests/ -v

# 运行特定测试
pytest tests/unit/test_screening.py -v

# 运行覆盖率测试
pytest tests/ --cov=backend --cov=src --cov-report=html
```

### 单元测试
```python
# tests/unit/backend/services/test_screening_service.py
import pytest
from unittest.mock import Mock, patch
from backend.services.screening_service import ScreeningService

class TestScreeningService:
    """筛查服务测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.service = ScreeningService()
    
    def test_screen_name_success(self):
        """测试成功筛查"""
        # Arrange
        name = "JOHN SMITH"
        expected_result = {"matches": [], "risk_level": "CLEAR"}
        
        # Act
        result = self.service.screen_name(name)
        
        # Assert
        assert result["risk_level"] == "CLEAR"
        assert "matches" in result
    
    def test_screen_name_with_matches(self):
        """测试有匹配的筛查"""
        # Arrange
        name = "JOHN SMITH"
        
        # Mock数据库返回匹配结果
        with patch.object(self.service, 'db') as mock_db:
            mock_db.get_cursor.return_value.__enter__.return_value.fetchall.return_value = [
                {"uid": "123", "name": "JOHN SMITH", "score": 95}
            ]
            
            # Act
            result = self.service.screen_name(name)
            
            # Assert
            assert result["matches_found"] > 0
            assert result["risk_level"] in ["HIGH", "CRITICAL"]
    
    def test_screen_name_validation_error(self):
        """测试输入验证错误"""
        # Arrange
        name = ""  # 空姓名
        
        # Act & Assert
        with pytest.raises(ValidationException):
            self.service.screen_name(name)
```

### 集成测试
```python
# tests/integration/test_api_endpoints.py
import pytest
import httpx
from fastapi.testclient import TestClient
from backend.main import app

class TestAPIEndpoints:
    """API端点集成测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.client = TestClient(app)
    
    def test_health_check(self):
        """测试健康检查端点"""
        response = self.client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "success"
    
    def test_screening_endpoint(self):
        """测试筛查端点"""
        response = self.client.post(
            "/api/v1/screening/check",
            json={"name": "JOHN SMITH"}
        )
        assert response.status_code == 200
        assert "data" in response.json()
    
    def test_authentication_required(self):
        """测试需要认证的端点"""
        response = self.client.get("/api/v1/auth/me")
        assert response.status_code == 401
```

### 性能测试
```python
# tests/performance/test_screening_performance.py
import pytest
import time
from backend.services.screening_service import ScreeningService

class TestScreeningPerformance:
    """筛查性能测试"""
    
    def test_screening_response_time(self):
        """测试筛查响应时间"""
        service = ScreeningService()
        
        start_time = time.time()
        result = service.screen_name("JOHN SMITH")
        end_time = time.time()
        
        response_time = end_time - start_time
        assert response_time < 2.0  # 响应时间应小于2秒
    
    def test_batch_screening_performance(self):
        """测试批量筛查性能"""
        service = ScreeningService()
        customers = [{"name": f"Customer {i}", "type": "individual"} for i in range(100)]
        
        start_time = time.time()
        result = service.batch_screen(customers)
        end_time = time.time()
        
        total_time = end_time - start_time
        avg_time_per_customer = total_time / len(customers)
        assert avg_time_per_customer < 0.1  # 每个客户平均处理时间应小于0.1秒
```

---

## 🐛 调试技巧

### 1. 日志调试
```python
# 使用loguru进行调试
from loguru import logger

# 设置调试级别
logger.add("debug.log", level="DEBUG")

# 调试信息
logger.debug("开始处理数据: {}", data)
logger.debug("数据库查询: {}", query)
logger.debug("查询结果: {}", result)
```

### 2. 断点调试
```python
# 使用pdb进行断点调试
import pdb

def process_data(data):
    pdb.set_trace()  # 设置断点
    result = complex_processing(data)
    return result
```

### 3. 性能调试
```python
# 使用cProfile进行性能分析
import cProfile
import pstats

def profile_function():
    """性能分析函数"""
    cProfile.run('your_function()', 'profile_output')
    
    # 分析结果
    stats = pstats.Stats('profile_output')
    stats.sort_stats('cumulative')
    stats.print_stats(10)  # 显示前10个最耗时的函数
```

### 4. 数据库调试
```python
# 启用SQL日志
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

# 检查慢查询
def check_slow_queries():
    """检查慢查询"""
    with db_manager.get_cursor() as cur:
        cur.execute("""
            SELECT query, mean_time, calls 
            FROM pg_stat_statements 
            ORDER BY mean_time DESC 
            LIMIT 10
        """)
        slow_queries = cur.fetchall()
        for query in slow_queries:
            print(f"慢查询: {query['query']} - 平均时间: {query['mean_time']}ms")
```

---

## ⚡ 性能优化

### 1. 数据库优化
```python
# 使用批量插入
def batch_insert_data(data_list):
    """批量插入数据"""
    with db_manager.get_cursor() as cur:
        cur.executemany("""
            INSERT INTO ofac_sdn_entries (uid, name, type) 
            VALUES (%s, %s, %s)
        """, data_list)

# 使用索引优化查询
def create_indexes():
    """创建索引"""
    with db_manager.get_cursor() as cur:
        cur.execute("CREATE INDEX IF NOT EXISTS idx_name ON ofac_sdn_entries(name)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_uid ON ofac_sdn_entries(uid)")
```

### 2. 缓存优化
```python
# 使用Redis缓存
from backend.core.cache import cache_service

def get_cached_data(key: str):
    """获取缓存数据"""
    cached_data = cache_service.get(key)
    if cached_data:
        return cached_data
    
    # 从数据库获取数据
    data = fetch_from_database()
    
    # 缓存数据
    cache_service.set(key, data, expire=3600)
    return data
```

### 3. 异步优化
```python
# 使用异步处理
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def process_batch_async(data_list):
    """异步批量处理"""
    with ThreadPoolExecutor(max_workers=4) as executor:
        tasks = [
            asyncio.get_event_loop().run_in_executor(
                executor, process_single_item, item
            )
            for item in data_list
        ]
        results = await asyncio.gather(*tasks)
    return results
```

---

## 🚀 部署流程

### 1. 开发环境部署
```bash
# 1. 克隆项目
git clone https://github.com/your-org/orionx.git
cd orionx

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境
cp env.example .env
# 编辑.env文件

# 5. 初始化数据库
python database/init_db.py

# 6. 启动服务
python -m uvicorn backend.main:app --reload --port 8000
streamlit run streamlit_app/app.py --server.port 8501
```

### 2. 测试环境部署
```bash
# 1. 构建Docker镜像
docker build -t orionx:latest .

# 2. 运行Docker容器
docker-compose up -d

# 3. 运行测试
pytest tests/ -v

# 4. 性能测试
pytest tests/performance/ -v
```

### 3. 生产环境部署
```bash
# 1. 配置生产环境
export ENV=production
export DB_HOST=your-db-host
export REDIS_URL=redis://your-redis-host:6379

# 2. 部署到生产环境
./deploy.sh --env production

# 3. 验证部署
curl http://your-domain/api/v1/health
curl http://your-domain:8501
```

---

## 📚 相关文档

- [API文档](API_DOCUMENTATION.md) - 完整的API参考
- [部署指南](DEPLOYMENT_GUIDE.md) - 生产环境部署
- [故障排除](TROUBLESHOOTING.md) - 问题解决指南
- [项目状态报告](PROJECT_STATUS_REPORT.md) - 项目完成情况

---

**开发指南版本**: v2.0.0  
**最后更新**: 2025-10-16  
**维护团队**: OrionX开发团队
