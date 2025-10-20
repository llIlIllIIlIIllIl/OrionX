# Cursor Rules 生成总结

**生成时间**: 2025-10-16  
**目的**: 为 OrionX 项目创建 AI 辅助开发规范

---

## 📋 已生成的规则

共生成 **6 个规则文件** + **2 个说明文档**：

### 1. project-structure.mdc ✅
**类型**: 始终应用 (alwaysApply: true)

**包含内容**:
- 项目整体架构（前后端分离）
- 技术栈介绍（FastAPI, Streamlit, PostgreSQL）
- 核心目录结构说明
- 关键文件路径引用
- 核心数据表说明
- 全局开发约定
- API 规范

**作用**: 为 AI 提供项目全局上下文，每次对话自动加载

---

### 2. backend-development.mdc ✅
**类型**: 文件匹配 (globs: backend/**/*.py, src/**/*.py)

**包含内容**:
- FastAPI 三层架构规范（Router → Service → Database）
- 路由层代码模板和最佳实践
- 服务层代码模板和数据库操作规范
- Pydantic 数据模型定义规范
- **数据库连接管理规范**（重点：使用 `with db_manager.get_cursor()`）
- Python 3.9+ 类型提示兼容性
- 分层错误处理规范
- Loguru 日志使用规范
- API 文档编写规范

**重点强调**:
- ✅ 使用 `with` 语句自动管理数据库连接
- ✅ 使用 `Optional[str]` 而非 `str | None`（Python 3.9 兼容）
- ✅ 使用 Loguru 而非 print
- ✅ 参数化查询防止 SQL 注入

---

### 3. frontend-development.mdc ✅
**类型**: 文件匹配 (globs: streamlit_app/**/*.py)

**包含内容**:
- Streamlit 多页面应用结构规范
- 页面命名规范（`NN_emoji_页面名称.py`）
- 标准页面模板
- **统一 API 调用规范**（通过 api_client）
- UI 组件使用示例（布局、输入、展示、消息）
- Session State 管理模式
- 性能优化技巧（缓存、避免重复请求）
- 侧边栏规范

**重点强调**:
- ✅ 始终通过 `api_client` 调用后端，不直接使用 `requests`
- ✅ 使用 `st.session_state` 管理状态
- ✅ 使用 `@st.cache_data` 优化性能
- ✅ 错误处理和友好提示

---

### 4. database-operations.mdc ✅
**类型**: 文件匹配 (globs: database/**/*.sql, database/**/*.py, backend/database/**/*.py)

**包含内容**:
- 数据库架构说明（schema_new.sql）
- 核心表结构详解
  - `ofac_parties` - 跨数据源聚合实体表
  - `ofac_publications` - 发布批次追溯
  - `ofac_sdn_entries` - SDN 主表
  - 关联表（locations, documents, relationships）
- **连接池管理规范**
- SQL 查询规范（参数化、批量插入、事务）
- **全文搜索规范**（GIN 索引、ts_rank）
- 索引管理和维护
- 性能优化技巧（EXPLAIN、分页）
- 数据库初始化和备份

**重点强调**:
- ✅ `with db_manager.get_cursor()` 自动释放连接
- ✅ 参数化查询：`cur.execute("SELECT * WHERE id = %s", (id,))`
- ✅ 批量插入：使用 `execute_batch`
- ✅ 全文搜索：使用 `to_tsvector` 和 `plainto_tsquery`

---

### 5. ofac-data-processing.mdc ✅
**类型**: 文件匹配 (globs: src/modules/ofac_*.py, scripts/*ofac*.py)

**包含内容**:
- OFAC 数据处理标准流程（下载→验证→解析→入库→审计）
- 核心模块说明
  - OFACDownloader - 下载器
  - OFACValidator - 验证器（XSD + 完整性）
  - OFACEnhancedXMLParser - Enhanced 解析器
  - OFACAdvancedXMLParser - Advanced 解析器
  - OFACDataLoaderPG - 数据加载器
  - OFACWorkflow - 工作流编排
- 数据源配置（config.yaml）
- **数据映射规范**（XML → 数据库表）
- 自动化任务（每日导入、APScheduler）
- 审计报告生成
- 错误处理和性能优化

**重点强调**:
- ✅ 标准五步流程
- ✅ XSD 验证确保数据质量
- ✅ 批量处理优化性能
- ✅ 审计日志完整记录

---

### 6. best-practices-checklist.mdc ✅
**类型**: 手动引用 (description: 项目最佳实践检查清单)

**包含内容**:
- 代码提交前检查清单（10 大类）
- 数据文件管理规范（避免冗余下载）
- 测试覆盖要求（0% → 60%+ 目标）
- 文件组织规范
- 数据库操作严格规范
- 安全性检查（密码、API密钥）
- 代码质量标准（类型提示、函数长度、日志）
- API 开发规范
- 前端开发规范（Streamlit）
- 依赖管理规范
- 性能优化检查
- Pull Request 自检清单
- 常见错误及解决方案

**重点强调**:
- ✅ 基于项目全面审查结果生成
- ✅ 包含已发现问题的预防措施
- ✅ 提供具体的代码示例和检查脚本
- ✅ 涵盖所有关键质量保证点

---

### 7. README.md ✅
**类型**: 规则说明文档

**包含内容**:
- 所有规则文件的列表和说明
- 规则应用方式（自动/手动）
- 适用场景说明
- 使用方式指南
- 规则更新流程
- 关键约定总结

---

## 🎯 规则设计原则

### 1. 分层清晰
- 全局规则（project-structure）
- 领域规则（backend, frontend, database, ofac）
- 避免重复，保持单一职责

### 2. 实用导向
- 提供具体代码模板
- 标注 ✅ 正确做法 和 ❌ 错误做法
- 包含常见问题解决方案

### 3. 引用明确
- 使用 `[filename](mdc:path/to/file)` 引用关键文件
- 便于 AI 快速定位相关代码

### 4. 持续更新
- 随项目演进更新规则
- 记录最佳实践和教训

---

## 📊 规则覆盖范围

### 文件类型覆盖
- ✅ Python 后端代码 (backend/**/*.py, src/**/*.py)
- ✅ Python 前端代码 (streamlit_app/**/*.py)
- ✅ SQL 文件 (database/**/*.sql)
- ✅ 数据库脚本 (database/**/*.py)
- ✅ OFAC 处理模块 (src/modules/ofac_*.py, scripts/*ofac*.py)
- ✅ 所有类型文件（通过最佳实践检查清单）

### 开发场景覆盖
- ✅ API 开发（路由、服务、模型）
- ✅ 前端页面开发（Streamlit）
- ✅ 数据库操作（查询、优化、维护）
- ✅ OFAC 数据处理（下载、解析、入库）
- ✅ 全文搜索实现
- ✅ **代码质量审查（新增）**
- ✅ **提交前检查（新增）**
- ✅ **最佳实践验证（新增）**

---

## 🔧 使用建议

### 对于开发者
1. 开始新功能前，先查阅对应的规则文件
2. 按照规则提供的模板和最佳实践编码
3. 发现规则不适用或需要更新时，及时反馈

### 对于 AI 辅助
1. 规则会根据当前编辑的文件自动加载
2. 可以在对话中明确提及规则："按照后端开发规范..."
3. 规则中的代码模板可直接参考使用

### 对于项目维护
1. 技术栈变更时更新 project-structure.mdc
2. 最佳实践改进时更新对应规则
3. 定期 review 规则的适用性

---

## 📈 预期效果

### 代码质量提升
- 统一的代码风格和结构
- 减少常见错误（连接泄漏、SQL 注入等）
- 提高代码可维护性

### 开发效率提升
- AI 能更准确理解项目结构和规范
- 减少重复解释和修正
- 快速生成符合规范的代码

### 知识传承
- 新团队成员快速上手
- 项目规范文档化
- 持续积累最佳实践

---

## 🔗 相关文档

- [Cursor Rules 目录](.cursor/rules/)
- [Cursor Rules README](.cursor/rules/README.md)
- [项目整体文档](../README.md)
- [数据库架构](../database/schema_new.sql)
- [OFAC 数据分析报告](./OFAC_DATA_ANALYSIS_REPORT.md)
- [Parties 搜索实现总结](./PARTIES_SEARCH_IMPLEMENTATION_SUMMARY.md)

---

**生成工具**: Cursor AI  
**项目**: OrionX - 反洗钱合规管理系统  
**维护**: OrionX 开发团队

---

**✨ Cursor Rules 已全部生成并可立即投入使用！**

