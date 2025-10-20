# OrionX Cursor Rules 说明

本目录包含 OrionX 项目的开发规范和最佳实践规则，用于指导 AI 辅助开发。

**规则总数**: 6 个规则文件 + 1 个说明文档

## 规则列表

### 1. project-structure.mdc
**应用方式**: 始终应用 (alwaysApply: true)

**内容**:
- 项目整体架构说明
- 技术栈介绍
- 核心目录结构
- 关键文件位置
- 开发约定

**适用场景**: 所有开发任务

---

### 2. backend-development.mdc
**应用方式**: 匹配文件 (globs: backend/**/*.py, src/**/*.py)

**内容**:
- FastAPI 后端开发规范
- 路由层、服务层、数据模型规范
- 数据库连接管理
- 类型提示规范（Python 3.9+ 兼容）
- 错误处理规范
- 日志规范
- API 文档规范

**适用场景**: 后端 API 开发、服务层开发

---

### 3. frontend-development.mdc
**应用方式**: 匹配文件 (globs: streamlit_app/**/*.py)

**内容**:
- Streamlit 多页面应用规范
- 页面结构模板
- API 调用规范（使用统一 api_client）
- UI 组件使用规范
- Session State 管理
- 性能优化技巧
- 侧边栏规范

**适用场景**: 前端页面开发、UI 组件开发

---

### 4. database-operations.mdc
**应用方式**: 匹配文件 (globs: database/**/*.sql, database/**/*.py, backend/database/**/*.py)

**内容**:
- 数据库架构说明
- 核心表结构
- 连接管理规范
- SQL 查询规范（参数化查询、批量插入）
- 全文搜索规范
- 索引管理
- 性能优化
- 数据库维护

**适用场景**: 数据库开发、SQL 查询、性能优化

---

### 5. ofac-data-processing.mdc
**应用方式**: 匹配文件 (globs: src/modules/ofac_*.py, scripts/*ofac*.py)

**内容**:
- OFAC 数据处理流程
- 核心模块（下载器、验证器、解析器、加载器）
- 数据源配置
- 数据映射规范
- 自动化任务
- 审计与日志
- 错误处理
- 性能优化

**适用场景**: OFAC 数据下载、解析、验证、入库

---

### 6. best-practices-checklist.mdc
**应用方式**: 手动引用 (description: 项目最佳实践检查清单和质量保证规范)

**内容**:
- 代码提交前检查清单
- 数据文件管理规范（避免冗余）
- 测试覆盖要求
- 文件组织规范
- 数据库操作严格规范
- 安全性检查
- 代码质量标准
- API 开发规范
- 前端开发规范
- 依赖管理规范
- 性能优化检查
- Pull Request 前自检清单
- 常见错误及解决方案

**适用场景**: 
- 代码审查时参考
- 提交前自检
- 新功能开发规划
- 问题排查和优化

**触发方式**: 使用描述如 "检查最佳实践"、"代码质量审查"、"提交前检查" 等

---

## 使用方式

### 自动应用
- `project-structure.mdc` 会在每次 AI 对话时自动加载
- 其他规则会根据当前编辑的文件类型自动匹配

### 手动引用
在与 AI 对话时，可以通过描述来触发特定规则：
- "按照后端开发规范..." → 触发 backend-development.mdc
- "创建 Streamlit 页面..." → 触发 frontend-development.mdc
- "数据库查询优化..." → 触发 database-operations.mdc
- "OFAC 数据处理..." → 触发 ofac-data-processing.mdc
- "检查最佳实践..." → 触发 best-practices-checklist.mdc
- "代码质量审查..." → 触发 best-practices-checklist.mdc
- "提交前检查..." → 触发 best-practices-checklist.mdc

---

## 规则更新

当项目架构或开发规范发生变化时，请及时更新对应的规则文件：

1. 编辑 `.cursor/rules/*.mdc` 文件
2. 保持 Markdown 格式
3. 更新文件内的代码示例和引用链接
4. 必要时更新本 README

---

## 关键约定总结

### 全局约定
- ✅ 中文注释和文档
- ✅ JSDoc 格式文档注释
- ✅ Loguru 日志而非 print
- ✅ Python 3.9+ 类型提示兼容

### 数据库约定
- ✅ 使用 `with db_manager.get_cursor()` 管理连接
- ✅ 参数化查询防止 SQL 注入
- ✅ 批量操作提高性能

### 前端约定
- ✅ 通过 api_client 调用后端 API
- ✅ 使用 Session State 管理状态
- ✅ 页面命名: `NN_emoji_页面名称.py`

### 后端约定
- ✅ FastAPI 分层架构（Router → Service → Database）
- ✅ Pydantic 数据模型验证
- ✅ 统一响应格式

---

**创建时间**: 2025-10-16  
**维护**: OrionX 开发团队

