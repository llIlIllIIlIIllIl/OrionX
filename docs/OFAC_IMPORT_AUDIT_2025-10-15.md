# OFAC 导入审计报告

- 日期: 2025-10-15
- 系统: OrionX 反洗钱合规管理系统
- 数据源: SDN_ENHANCED.ZIP → SDN_ENHANCED.XML (ENHANCED XML)
- 文件路径: `data/ofac/sdn_enhanced_20251015_235346/SDN_ENHANCED.XML`
- 文件大小: 6.06 MB
- MD5: `077a6b9eea0e218ccaa50a53691f3af5`

## 验证结果
- XSD 验证: 通过
- 记录数验证: 通过 (18245)
- 必填字段验证: 通过
- 整体验证: 通过

## 入库统计
- ofac_sdn_entries: 18245
- ofac_sdn_programs: 21471
- ofac_sdn_aliases_strong: 24283
- ofac_sdn_addresses: 23975
- ofac_sdn_nationalities: 0
- ofac_sdn_citizenships: 0
- ofac_sdn_dates_of_birth: 0
- ofac_sdn_places_of_birth: 0
- ofac_sdn_ids: 0
- ofac_sdn_vessel_info: 0

说明: 若批次为 entity-only 数据，个人信息相关表（DOB/POB/IDs）为空属正常。

## 处理流程摘要
1. 清库: 截断 OFAC 相关表并重置序列
2. 下载: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.ZIP
3. 解压: SDN_ENHANCED.XML
4. 校验:
   - XSD: ENHANCED_XML.xsd (离线缓存)
   - 记录数统计: 18245
   - 必填字段: 名称、项目等关键字段通过
5. 解析: ENHANCED XML 解析器（entity/individual + 命名空间）
6. 入库: PostgreSQL (主表与关联表批量写入)

---
本报告由系统自动生成，用于满足合规审计与追溯需求。
