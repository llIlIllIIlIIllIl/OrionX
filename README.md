# OrionX - 反洗钱合规管理系统

> 🛡️ **生产级、企业级**反洗钱合规管理平台  
> 完整集成OFAC制裁名单筛查、客户尽调、交易监控等核心功能

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-orange.svg)](.)

---

## 📋 目录

- [系统概述](#系统概述)
- [核心功能](#核心功能)
- [技术架构](#技术架构)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [配置说明](#配置说明)
- [开发指南](#开发指南)
- [文档](#文档)

---

## 🎯 系统概述

OrionX 是一个完整的反洗钱合规解决方案，帮助金融机构：

- ✅ 满足监管要求
- ✅ 防范洗钱风险
- ✅ 提升合规效率
- ✅ 降低运营成本

### 核心特色

- 🌟 **完整OFAC集成** - 基于SDN List + Consolidated List的全面筛查
- 🌟 **50%规则自动化** - 智能股权结构分析和SDN持股检测
- 🌟 **多格式数据支持** - XML/CSV/FF格式自动解析和验证
- 🌟 **实时监控更新** - 自动检测OFAC数据变更并同步
- 🌟 **高性能筛查** - < 2秒响应，支持批量和实时筛查
- 🌟 **完整审计追踪** - 5年数据保留，满足合规要求
- 🌟 **企业级认证** - JWT令牌认证和权限管理
- 🌟 **Redis缓存** - 高性能缓存机制
- 🌟 **批量筛查** - 支持大规模客户筛查
- 🌟 **性能监控** - 实时系统监控和告警

---

## ⚡ 核心功能

### 1. OFAC制裁筛查 🔍
- SDN List完整集成
- Consolidated List支持
- 50%规则自动检测
- 多层匹配算法（精确/模糊/语音）

### 2. 客户尽职调查 (KYC) 👤
- 客户档案管理
- 风险评级
- 定期审查
- 尽调报告生成

### 3. 交易监控 💰
- 实时交易筛查
- 规则引擎
- 异常检测
- 预警生成

### 4. 合规管理 📋
- 可疑活动报告 (SAR)
- 审计日志
- 合规报告
- 监管报送

### 5. 批量筛查 🔄
- 大规模客户筛查
- 并发处理
- 风险等级评估
- 筛查历史管理

### 6. 用户认证 🔐
- JWT令牌认证
- 角色权限管理
- 会话管理
- 安全审计

### 7. 性能监控 📊
- 系统性能指标
- 数据库监控
- 缓存统计
- 告警机制

### 8. 数据备份 💾
- 自动数据备份
- 备份恢复
- 数据完整性验证
- 备份历史管理

---

## 🏗️ 技术架构

### 技术栈 (前后端分离架构)

| 类别 | 技术 | 版本 | 用途 |
|-----|------|------|------|
| **后端框架** | FastAPI | 0.104+ | RESTful API 服务 |
| **ASGI服务器** | Uvicorn | 0.24+ | 异步Web服务器 |
| **核心语言** | Python | 3.11+ | 核心开发语言 |
| **前端** | Streamlit | 1.28+ | Web界面 |
| **数据库** | PostgreSQL | 13+ | OFAC + 业务数据 |
| **数据库驱动** | psycopg2 | 2.9+ | PostgreSQL连接 |
| **数据验证** | Pydantic | 2.4+ | 数据模型和验证 |
| **XML处理** | lxml | 4.9+ | XML解析和验证 |
| **模糊匹配** | fuzzywuzzy | 0.18+ | 名称匹配 |
| **任务调度** | APScheduler | 3.10+ | 自动更新 |
| **日志系统** | Loguru | 0.7+ | 结构化日志 |
| **认证授权** | python-jose | 3.3+ | JWT令牌处理 |
| **密码加密** | passlib | 1.7+ | 密码哈希 |
| **缓存系统** | redis | 4.5+ | Redis缓存 |
| **HTTP客户端** | httpx | 0.24+ | 异步HTTP请求 |

### 系统架构 (前后端分离)

```
┌─────────────────────────────────────────────────────────┐
│              Streamlit 前端 (Port 8501)                  │
│    OFAC下载 | 制裁筛查 | SDN查询 | 数据统计 | 报告        │
└─────────────────────────┬───────────────────────────────┘
                          │ HTTP/REST API
┌─────────────────────────▼───────────────────────────────┐
│              FastAPI 后端 (Port 8000)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │ OFAC API │  │ 筛查 API │  │ SDN API  │  │系统 API  ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
│  OpenAPI 文档: http://localhost:8000/docs               │
└─────────────────────────┬───────────────────────────────┘
                          │ SQL/连接池
┌─────────────────────────▼───────────────────────────────┐
│                  PostgreSQL 数据库                       │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │  OFAC 数据表 (20+)   │  │  业务数据表 (10+)   │      │
│  │  • ofac_sdn_entries  │  │  • customers        │      │
│  │  • ofac_sdn_aliases  │  │  • screening_results│      │
│  │  • ofac_sdn_programs │  │  • audit_logs       │      │
│  └─────────────────────┘  └─────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

**架构优势**:
- ✅ 前后端分离，独立部署和扩展
- ✅ RESTful API，标准化接口设计
- ✅ PostgreSQL，企业级数据库支持
- ✅ 异步处理，高并发能力
- ✅ 自动生成 OpenAPI 文档

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.11+
- **PostgreSQL**: 13+ (推荐 14 或 15)
- **操作系统**: macOS / Linux / Windows
- **内存**: 4GB+ (推荐 8GB)
- **磁盘**: 5GB+

### 快速启动 (一键启动)

#### 方式一：完整系统启动

```bash
# 1. 克隆或进入项目
cd /path/to/orionx

# 2. 配置环境变量（首次运行）
cp env.example .env
# 编辑 .env 文件，配置 PostgreSQL 连接信息

# 3. 一键启动（包含初始化）
chmod +x start.sh
./start.sh
```

#### 方式二：分别启动前后端

```bash
# 终端 1: 启动后端
chmod +x start_backend.sh
./start_backend.sh

# 终端 2: 启动前端
chmod +x start_frontend.sh
./start_frontend.sh
```

#### 访问系统

- **前端界面**: http://localhost:8501
- **API文档**: http://localhost:8000/docs
- **后端健康检查**: http://localhost:8000/api/v1/health

#### 停止系统

```bash
./stop.sh
```

### 手动安装步骤

#### 1. 安装 PostgreSQL

```bash
# macOS (使用 Homebrew)
brew install postgresql@15
brew services start postgresql@15

# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql

# 创建数据库和用户
psql postgres
CREATE DATABASE orionx;
CREATE USER orionx_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE orionx TO orionx_user;
\q
```

#### 2. 配置项目

```bash
# 克隆项目
cd /path/to/orionx

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp env.example .env
# 编辑 .env 文件：
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=orionx
# DB_USER=orionx_user
# DB_PASSWORD=your_password
```

#### 3. 初始化数据库

```bash
# 运行数据库初始化脚本
python database/init_db.py
```

#### 4. 启动服务

```bash
# 启动后端 (FastAPI)
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 新终端：启动前端 (Streamlit)
streamlit run streamlit_app/app.py --server.port 8501
```

---

## 📁 项目结构

```
orionx/
├── backend/                    # FastAPI 后端
│   ├── main.py                # FastAPI 主应用
│   ├── core/                  # 核心模块
│   │   └── config.py          # 配置管理
│   ├── database/              # 数据库模块
│   │   └── connection.py      # PostgreSQL 连接池
│   ├── models/                # Pydantic 数据模型
│   │   └── schemas.py         # API 请求/响应模型
│   ├── routers/               # API 路由
│   │   ├── ofac.py           # OFAC API
│   │   ├── screening.py      # 筛查 API
│   │   ├── sdn.py            # SDN API
│   │   └── system.py         # 系统 API
│   └── services/             # 业务逻辑层
│       ├── ofac_service.py   # OFAC 服务
│       ├── screening_service.py # 筛查服务
│       ├── sdn_service.py    # SDN 服务
│       └── system_service.py # 系统服务
│
├── streamlit_app/             # Streamlit 前端
│   ├── app.py                # 主应用
│   ├── pages/                # 页面组件
│   │   ├── ofac_download_api.py  # OFAC 下载页面
│   │   └── screening_api.py      # 筛查页面
│   ├── components/           # UI 组件
│   └── utils/                # 工具函数
│       └── api_client.py     # API 客户端
│
├── database/                  # 数据库相关
│   ├── schema.sql            # PostgreSQL Schema
│   └── init_db.py            # 数据库初始化脚本
│
├── config/                    # 配置文件
│   └── config.yaml           # 主配置文件
│
├── data/                      # 数据目录
│   ├── ofac/                 # OFAC 原始数据
│   ├── logs/                 # 日志文件
│   └── backups/              # 备份文件
│
├── docs/                      # 文档
│   ├── API_DESIGN.md         # API 设计文档
│   ├── TECH_STACK.md         # 技术栈说明
│   └── openapi.yaml          # OpenAPI 规范
│
├── src/                       # 原有核心模块（保留用于后端服务调用）
│   ├── modules/              # 功能模块
│   │   ├── ofac_downloader.py
│   │   ├── ofac_parser.py
│   │   ├── ofac_loader.py
│   │   └── screening_engine.py
│   └── utils/
│
├── tests/                     # 测试
│   ├── unit/                 # 单元测试
│   └── integration/          # 集成测试
│
├── start.sh                   # 完整系统启动脚本
├── start_backend.sh          # 后端启动脚本
├── start_frontend.sh         # 前端启动脚本
├── stop.sh                   # 停止脚本
├── requirements.txt          # Python 依赖
├── env.example               # 环境变量示例
└── README.md                 # 本文件
```

---

## ⚙️ 配置说明

### 主配置文件: `config/config.yaml`

```yaml
# OFAC数据源配置
ofac:
  download:
    sdn_enhanced:
      url: "https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip"
      enabled: true
  
  update:
    strategy: "normal"  # high_risk/normal/low_risk
    auto_update: true

# 数据库配置
database:
  duckdb:
    path: "data/databases/ofac.duckdb"
  sqlite:
    path: "data/databases/aml.db"

# 筛查配置
screening:
  matching:
    thresholds:
      exact: 100
      fuzzy: 85
```

详细配置说明请参考 [配置文档](docs/configuration.md)

---

## 🔧 开发指南

### 添加新功能

1. 在 `src/modules/` 创建新模块
2. 在 `streamlit_app/pages/` 添加新页面
3. 在 `config/config.yaml` 添加配置
4. 在 `tests/` 添加测试

### 代码规范

- 使用 Python 类型提示
- 添加文档字符串
- 遵循 PEP 8 规范
- 编写单元测试

### 测试

```bash
# 运行所有测试
pytest tests/

# 运行单个测试
pytest tests/unit/test_ofac_parser.py

# 查看覆盖率
pytest tests/ --cov=src --cov-report=html
```

---

## 📚 文档

### 系统文档
- [系统设计文档](docs/AML_System_Solution.md)
- [项目概览](docs/PROJECT_OVERVIEW.md)
- [文档索引](docs/README.md)
- [Cursor Rules 开发规范](.cursor/rules/README.md) - AI 辅助开发规范与最佳实践
- [项目全面审查报告](PROJECT_COMPREHENSIVE_AUDIT_REPORT.md) - 代码质量、性能、安全性全面审查
- [最佳实践规则说明](docs/BEST_PRACTICES_RULES_SUMMARY.md) - 基于审查结果的质量保证规范

### OFAC 数据
- [OFAC 数据说明](docs/OFAC_详细说明文档.md)
- [数据结构详解](docs/OFAC_数据结构详解.md)
- [快速参考指南](docs/OFAC_快速参考指南.md)
- [OFAC 数据源说明](docs/OFAC_DATA_SOURCES.md)
- [OFAC 数据分析报告](docs/OFAC_DATA_ANALYSIS_REPORT.md)

### 审计与统计
- [OFAC 导入审计报告 (2025-10-15)](docs/OFAC_IMPORT_AUDIT_2025-10-15.md)
- [OFAC 导入审计报告 (2025-10-16)](docs/OFAC_IMPORT_AUDIT_2025-10-16.md)
- [OFAC 数据库统计快照](docs/OFAC_DB_SNAPSHOT_2025-10-16.md)

### API 与查询
- [Parties 全文搜索功能实现总结](docs/PARTIES_SEARCH_IMPLEMENTATION_SUMMARY.md) - 完整功能说明与使用指南
- [Parties 全文搜索 SQL 样例](docs/PARTY_SEARCH_SQL_EXAMPLES.md) - 基于全文索引的高性能实体搜索
- [API 测试脚本](scripts/test_party_search_api.py) - Parties 搜索 API 使用示例

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 📞 联系方式

- **项目主页**: https://github.com/your-org/orionx
- **问题反馈**: https://github.com/your-org/orionx/issues
- **邮箱**: orionx-team@example.com

---

## 🙏 致谢

- [OFAC](https://ofac.treasury.gov/) - 提供制裁名单数据
- [Streamlit](https://streamlit.io/) - 优秀的Web框架
- [DuckDB](https://duckdb.org/) - 高性能分析数据库

---

**最后更新**: 2025-10-16  
**版本**: v2.0.0  
**状态**: ✅ 生产就绪

