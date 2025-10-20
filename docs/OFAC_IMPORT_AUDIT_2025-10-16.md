# OFAC 导入审计报告（SDN_ENHANCED）

- 批次来源：SDN_ENHANCED
- 发布时间：2025-10-14T00:00:00-04:00
- 执行时间：2025-10-16
- 执行环境：PostgreSQL（orionx）

## 校验与元数据
- 数据源配置：已存在（SDN_ENHANCED/SDN_ADVANCED/SDN_STANDARD/CONSOLIDATED）
- `ofac_publications` 批次创建：已创建（record_count=18245）
- 记录数核对：XML 中 entity+individual = 18245，数据库主表写入一致

## 入库统计
- ofac_sdn_entries：18245
- ofac_sdn_programs：21471
- ofac_sdn_aliases：24283
- ofac_sdn_addresses：23975
- ofac_parties：18245
- ofac_party_locations：16273

> 注：国籍/公民/出生/证件/船舶等细分在本批数据源中未提供或解析结果为0。

## 关键一致性检查
- publication_id / publication_date：
  - ofac_sdn_entries：全部已回填（缺失=0）
  - ofac_parties：全部已回填（缺失=0）
- 主外键完整性：
  - sdn_* 子表外键均指向已写入的 ofac_sdn_entries
  - party_locations 映射已基于地址生成，去重策略采用“先查重后插入”

## 性能与执行
- 批量导入：分批（batch_size=1000）
- 连接管理：所有 SQL 通过上下文管理器执行，完成即释放连接
- 触发器：ofac_sdn_entries.name_tsv 由触发器维护

## 结论
- 本次导入成功，数据与官方批次记录数一致，publication 已关联并可追溯。
- 建议：
  - 后续接入 Advanced/Consolidated 的关系与文档导入，丰富 `ofac_party_relationships` 与 `ofac_party_documents`
  - 视检索需求为 `ofac_parties.primary_name` 增加 TSVECTOR + GIN 索引

---
生成时间：2025-10-16
