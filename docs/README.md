# OrionX 文档中心

> 📚 **OrionX 反洗钱合规管理系统完整文档**  
> 🎯 **一站式文档导航，快速找到所需信息**

---

## 📋 文档导航

### 🚀 快速开始
- [**项目概览**](PROJECT_OVERVIEW.md) - 系统整体介绍
- [**快速开始指南**](../README.md#快速开始) - 5分钟快速部署
- [**技术栈说明**](TECH_STACK.md) - 技术选型详解
- [**API设计文档**](API_DESIGN.md) - RESTful API设计

### 🏗️ 系统架构
- [**AML系统方案**](AML_System_Solution.md) - 完整业务方案
- [**项目结构说明**](../README.md#项目结构) - 代码组织结构
- [**数据库设计**](../database/schema_new.sql) - 数据库架构
- [**部署架构图**](DEPLOYMENT_ARCHITECTURE.md) - 生产环境部署

### 📊 OFAC数据处理
- [**OFAC数据源说明**](OFAC_DATA_SOURCES.md) - 数据源配置
- [**OFAC数据结构详解**](OFAC_数据结构详解.md) - 数据模型说明
- [**OFAC详细说明文档**](OFAC_详细说明文档.md) - 完整数据说明
- [**OFAC快速参考指南**](OFAC_快速参考指南.md) - 快速查询指南
- [**OFAC文件完整说明**](OFAC_文件完整说明.md) - 文件格式说明

### 🔍 功能模块
- [**Parties搜索功能**](PARTIES_SEARCH_IMPLEMENTATION_SUMMARY.md) - 全文搜索实现
- [**Parties搜索SQL样例**](PARTY_SEARCH_SQL_EXAMPLES.md) - 查询示例
- [**筛查引擎说明**](SCREENING_ENGINE.md) - 匹配算法详解
- [**50%规则检查**](FIFTY_PERCENT_RULE.md) - 合规规则说明

### 📈 开发与维护
- [**开发规范**](DEVELOPMENT_GUIDE.md) - 代码开发规范
- [**最佳实践**](BEST_PRACTICES.md) - 项目最佳实践
- [**测试指南**](TESTING_GUIDE.md) - 测试策略和用例
- [**性能优化**](PERFORMANCE_OPTIMIZATION.md) - 性能调优指南

### 📋 审计与报告
- [**OFAC导入审计 (2025-10-15)**](OFAC_IMPORT_AUDIT_2025-10-15.md) - 历史审计报告
- [**OFAC导入审计 (2025-10-16)**](OFAC_IMPORT_AUDIT_2025-10-16.md) - 最新审计报告
- [**OFAC数据库快照**](OFAC_DB_SNAPSHOT_2025-10-16.md) - 数据库统计
- [**OFAC数据分析报告**](OFAC_DATA_ANALYSIS_REPORT.md) - 数据分析结果

### 🔧 运维与部署
- [**部署指南**](DEPLOYMENT_GUIDE.md) - 生产环境部署
- [**配置管理**](CONFIGURATION.md) - 系统配置说明
- [**监控告警**](MONITORING.md) - 系统监控配置
- [**故障排除**](TROUBLESHOOTING.md) - 常见问题解决

### 📚 开发历史
- [**项目重命名总结**](development/项目重命名总结.md) - 项目演进历史
- [**框架创建总结**](development/框架创建总结报告.md) - 框架搭建过程
- [**核心功能开发总结**](development/核心功能开发总结.md) - 功能开发历程
- [**最终开发完成报告**](development/最终开发完成报告.md) - 项目完成总结

---

## 🎯 按角色导航

### 👨‍💼 业务用户
- [系统概览](../README.md#系统概述)
- [核心功能](../README.md#核心功能)
- [快速开始](../README.md#快速开始)
- [用户手册](USER_MANUAL.md)

### 👨‍💻 开发人员
- [开发指南](DEVELOPMENT_GUIDE.md)
- [API文档](API_DESIGN.md)
- [代码规范](CODE_STANDARDS.md)
- [测试指南](TESTING_GUIDE.md)

### 🔧 运维人员
- [部署指南](DEPLOYMENT_GUIDE.md)
- [配置管理](CONFIGURATION.md)
- [监控告警](MONITORING.md)
- [故障排除](TROUBLESHOOTING.md)

### 📊 数据分析师
- [OFAC数据结构](OFAC_数据结构详解.md)
- [数据源说明](OFAC_DATA_SOURCES.md)
- [查询示例](PARTY_SEARCH_SQL_EXAMPLES.md)
- [分析报告](OFAC_DATA_ANALYSIS_REPORT.md)

---

## 📖 文档类型说明

### 📋 核心文档
- **README.md** - 项目主文档，快速入门
- **PROJECT_OVERVIEW.md** - 系统整体介绍
- **API_DESIGN.md** - API设计规范

### 🔍 功能文档
- **OFAC_*.md** - OFAC数据处理相关
- **SCREENING_*.md** - 筛查功能相关
- **PARTIES_*.md** - 实体搜索相关

### 📈 开发文档
- **DEVELOPMENT_*.md** - 开发相关文档
- **TESTING_*.md** - 测试相关文档
- **PERFORMANCE_*.md** - 性能优化文档

### 📊 报告文档
- **AUDIT_*.md** - 审计报告
- **ANALYSIS_*.md** - 分析报告
- **SUMMARY_*.md** - 总结报告

---

## 🔄 文档更新日志

| 日期 | 版本 | 更新内容 |
|------|------|----------|
| 2025-10-16 | v2.0.0 | 新增批量筛查、用户认证、性能监控等文档 |
| 2025-10-15 | v1.0.0 | 初始文档结构创建 |

---

## 🤝 贡献文档

### 如何更新文档
1. 编辑对应的Markdown文件
2. 更新本索引文件
3. 提交Pull Request
4. 更新文档版本

### 文档规范
- 使用Markdown格式
- 包含目录结构
- 添加更新时间
- 保持格式一致

---

## 📞 文档支持

- **文档问题**: 提交GitHub Issue
- **内容建议**: 提交Pull Request
- **格式问题**: 联系开发团队

---

**文档中心版本**: v2.0.0  
**最后更新**: 2025-10-16  
**维护团队**: OrionX开发团队
