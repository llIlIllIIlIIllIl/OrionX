# OrionX 技术栈说明

## 架构概述

OrionX 采用**前后端分离架构**，后端提供 RESTful API，前端通过 HTTP 调用后端服务。

```
┌─────────────────────────────────────────────┐
│                  用户界面                    │
│         Streamlit Frontend (Port 8501)      │
└─────────────────┬───────────────────────────┘
                  │ HTTP/REST API
┌─────────────────▼───────────────────────────┐
│             FastAPI Backend                 │
│          RESTful API (Port 8000)            │
└─────────────────┬───────────────────────────┘
                  │ SQL
┌─────────────────▼───────────────────────────┐
│          PostgreSQL Database                │
│         OFAC 数据 + 业务数据                 │
└─────────────────────────────────────────────┘
```

## 技术栈详情

### 后端 (Backend)

| 技术 | 版本 | 用途 |
|------|------|------|
| **Python** | 3.11+ | 编程语言 |
| **FastAPI** | 0.104.1 | Web 框架，提供 RESTful API |
| **Uvicorn** | 0.24.0 | ASGI 服务器 |
| **PostgreSQL** | 13+ | 关系型数据库 |
| **psycopg2** | 2.9.9 | PostgreSQL 驱动 |
| **Pydantic** | 2.4.0 | 数据验证和序列化 |
| **Loguru** | 0.7.2 | 日志系统 |

**主要特性**:
- 完全异步的 API 设计
- OpenAPI/Swagger 自动文档生成
- 请求/响应数据验证
- 统一的错误处理
- CORS 跨域支持
- 连接池管理

### 前端 (Frontend)

| 技术 | 版本 | 用途 |
|------|------|------|
| **Streamlit** | 1.28.0 | Web UI 框架 |
| **Pandas** | 2.1.0 | 数据处理 |
| **Plotly** | 5.17.0 | 数据可视化 |
| **Requests** | 2.31.0 | HTTP 客户端 |

**主要特性**:
- 通过 API 客户端与后端通信
- 响应式布局
- 实时数据刷新
- 交互式图表

### 数据库 (Database)

#### PostgreSQL Schema

**OFAC 数据表** (约 20+ 张表):
- `ofac_sdn_entries` - SDN 主表
- `ofac_sdn_programs` - 制裁项目
- `ofac_sdn_aliases_strong/weak` - 别名表
- `ofac_sdn_addresses` - 地址表
- `ofac_sdn_ids` - 证件信息
- `ofac_sdn_nationalities` - 国籍表
- `ofac_sdn_citizenships` - 公民身份
- `ofac_sdn_dates_of_birth` - 出生日期
- `ofac_sdn_places_of_birth` - 出生地点
- `ofac_sdn_vessel_info` - 船舶信息
- `ofac_download_log` - 下载日志

**业务数据表**:
- `customers` - 客户表
- `screening_results` - 筛查结果
- `screening_matches` - 筛查匹配详情
- `fifty_percent_rule_checks` - 50%规则检查
- `false_positives` - 误报管理
- `audit_logs` - 审计日志

**性能优化**:
- 主键索引
- 外键约束
- 复合索引（姓名、类型、国家等）
- 全文搜索索引 (GIN)
- 触发器（自动更新 updated_at）
- 物化视图（统计查询）

### 核心库

#### 数据处理
- **lxml** (4.9.3) - XML 解析
- **xmlschema** (2.5.0) - XSD 验证
- **PyYAML** (6.0.1) - 配置文件解析

#### 模糊匹配
- **fuzzywuzzy** (0.18.0) - 模糊字符串匹配
- **python-Levenshtein** (0.21.1) - 编辑距离算法
- **jellyfish** (1.0.0) - 语音匹配算法

#### 任务调度
- **APScheduler** (3.10.4) - 定时任务调度

## API 设计

### RESTful API 端点

| 模块 | 端点 | 方法 | 说明 |
|------|------|------|------|
| **OFAC** | `/api/v1/ofac/download` | POST | 下载 OFAC 数据 |
| | `/api/v1/ofac/downloads` | GET | 查询下载历史 |
| | `/api/v1/ofac/validate` | POST | 验证数据 |
| | `/api/v1/ofac/ingest` | POST | 解析入库 |
| **筛查** | `/api/v1/screening/check` | POST | 执行筛查 |
| | `/api/v1/screening/batch` | POST | 批量筛查 |
| | `/api/v1/screening/history` | GET | 筛查历史 |
| **SDN** | `/api/v1/sdn/entries` | GET | 查询 SDN 列表 |
| | `/api/v1/sdn/entries/{uid}` | GET | 获取 SDN 详情 |
| **系统** | `/api/v1/database/stats` | GET | 数据库统计 |
| | `/api/v1/health` | GET | 健康检查 |

### API 文档

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## 数据流

### 1. OFAC 数据下载流程

```
前端 → POST /api/v1/ofac/download
         ↓
      后端服务
         ↓
    [下载模块] → 下载 ZIP → 解压 → MD5 校验
         ↓
    [验证模块] → XSD 验证 → 完整性检查
         ↓
    [解析模块] → 解析 XML → 提取数据
         ↓
    [加载模块] → 批量插入 → PostgreSQL
         ↓
      返回结果 → 前端显示
```

### 2. 筛查流程

```
前端 → POST /api/v1/screening/check
         ↓
      后端服务
         ↓
    [筛查引擎] → 名称规范化
         ↓
      多层匹配算法:
      - 精确匹配
      - 模糊匹配 (FuzzyWuzzy)
      - 编辑距离 (Levenshtein)
      - Token 匹配
      - 语音匹配 (Phonetic)
         ↓
      风险等级计算
         ↓
      50% 规则检查
         ↓
      保存结果 → PostgreSQL
         ↓
      返回结果 → 前端显示
```

## 配置管理

### 配置文件层级

1. **config/config.yaml** - 主配置文件
   - 应用配置
   - API 配置
   - 数据库配置
   - OFAC 配置
   - 筛查配置
   - 调度任务配置
   - 日志配置
   - 安全配置

2. **.env** - 环境变量（敏感信息）
   - 数据库密码
   - API 密钥
   - JWT 密钥

3. **代码内默认值** - 后备配置

## 安全性

### 数据库安全
- 使用连接池，防止连接泄露
- 参数化查询，防止 SQL 注入
- 密码使用环境变量，不硬编码

### API 安全
- CORS 配置限制
- 请求体验证 (Pydantic)
- 错误信息脱敏
- 日志不记录敏感信息

### 数据脱敏
- 客户证件号部分隐藏
- 日志中敏感字段加密
- 对外响应脱敏处理

## 性能优化

### 数据库优化
- 索引优化（B-tree, GIN）
- 批量插入（减少事务次数）
- 连接池复用
- 查询优化（JOIN, WHERE）

### API 优化
- 异步处理 (async/await)
- 分页查询
- 响应数据压缩
- 缓存机制（计划中）

### 前端优化
- 懒加载
- 虚拟滚动（大数据集）
- 会话状态管理

## 扩展性

### 水平扩展
- FastAPI 支持多进程/多线程
- PostgreSQL 支持主从复制
- 可添加 Redis 缓存层
- 可添加消息队列（Celery）

### 功能扩展
- 插件化架构
- 模块化设计
- API 版本控制 (/api/v1, /api/v2)

## 监控与日志

### 日志系统
- Loguru 结构化日志
- 文件轮转（500 MB）
- 日志保留（30天）
- 日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL

### 监控指标
- API 响应时间
- 数据库查询性能
- 系统资源使用
- 错误率统计

## 开发工具

### 推荐 IDE
- VSCode + Python 扩展
- PyCharm Professional

### 推荐工具
- Postman/Insomnia - API 测试
- DBeaver/pgAdmin - 数据库管理
- Docker - 容器化部署（计划中）

## 部署建议

### 开发环境
- Python 虚拟环境 (venv)
- 本地 PostgreSQL
- 配置文件本地化

### 生产环境
- Gunicorn + Uvicorn Workers
- PostgreSQL 集群
- Nginx 反向代理
- Systemd 服务管理
- Docker + Kubernetes（可选）

