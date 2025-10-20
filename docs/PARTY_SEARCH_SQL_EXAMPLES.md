# OFAC Parties 全文搜索 SQL 样例

本文档提供基于 `ofac_parties` 表全文索引的SQL查询样例。

## 索引说明

已为 `ofac_parties.primary_name` 创建GIN函数索引：
```sql
CREATE INDEX idx_parties_primary_name_tsv_gin 
ON ofac_parties 
USING GIN (to_tsvector('simple', COALESCE(primary_name,'')));
```

## 基础查询样例

### 1. 简单全文搜索

```sql
-- 搜索包含 "Putin" 的实体
SELECT 
    id, 
    party_type, 
    primary_name, 
    data_source, 
    list_type,
    external_ref
FROM ofac_parties
WHERE to_tsvector('simple', COALESCE(primary_name,'')) @@ plainto_tsquery('simple', 'Putin')
LIMIT 20;
```

### 2. 带相关性排序的搜索

```sql
-- 搜索并按相关性排序
SELECT 
    id,
    party_type,
    primary_name,
    data_source,
    list_type,
    ts_rank(
        to_tsvector('simple', COALESCE(primary_name,'')), 
        plainto_tsquery('simple', 'Bank')
    ) as relevance_rank
FROM ofac_parties
WHERE to_tsvector('simple', COALESCE(primary_name,'')) @@ plainto_tsquery('simple', 'Bank')
ORDER BY relevance_rank DESC, publication_date DESC
LIMIT 20;
```

### 3. 多词搜索

```sql
-- 搜索同时包含多个词的实体
SELECT 
    id,
    primary_name,
    party_type,
    data_source,
    ts_rank(
        to_tsvector('simple', COALESCE(primary_name,'')), 
        plainto_tsquery('simple', 'North Korea Company')
    ) as rank
FROM ofac_parties
WHERE to_tsvector('simple', COALESCE(primary_name,'')) 
    @@ plainto_tsquery('simple', 'North Korea Company')
ORDER BY rank DESC
LIMIT 20;
```

## 带过滤条件的查询

### 4. 按数据源过滤

```sql
-- 只搜索 SDN_ENHANCED 数据源
SELECT 
    id,
    primary_name,
    party_type,
    data_source,
    list_type
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) @@ plainto_tsquery('simple', 'Company')
    AND data_source = 'SDN_ENHANCED'
ORDER BY publication_date DESC
LIMIT 20;
```

### 5. 按实体类型过滤

```sql
-- 只搜索个人（individual）类型
SELECT 
    id,
    primary_name,
    party_type,
    data_source,
    external_ref
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) @@ plainto_tsquery('simple', 'Vladimir')
    AND party_type = 'individual'
ORDER BY publication_date DESC
LIMIT 20;
```

### 6. 组合多个过滤条件

```sql
-- 搜索 SDN 列表中的实体类型实体
SELECT 
    id,
    primary_name,
    party_type,
    data_source,
    list_type,
    ts_rank(
        to_tsvector('simple', COALESCE(primary_name,'')), 
        plainto_tsquery('simple', 'Shipping')
    ) as rank
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Shipping')
    AND list_type = 'SDN'
    AND party_type = 'entity'
ORDER BY rank DESC, publication_date DESC
LIMIT 20;
```

## 关联查询样例

### 7. 搜索实体及其地点信息

```sql
-- 搜索实体并显示关联的地点信息
SELECT 
    p.id,
    p.primary_name,
    p.party_type,
    p.data_source,
    l.country,
    l.city,
    pl.location_role,
    ts_rank(
        to_tsvector('simple', COALESCE(p.primary_name,'')), 
        plainto_tsquery('simple', 'Russia')
    ) as rank
FROM ofac_parties p
LEFT JOIN ofac_party_locations pl ON p.id = pl.party_id
LEFT JOIN ofac_locations l ON pl.location_id = l.id
WHERE 
    to_tsvector('simple', COALESCE(p.primary_name,'')) 
        @@ plainto_tsquery('simple', 'Russia')
ORDER BY rank DESC
LIMIT 20;
```

### 8. 搜索实体及其证件信息

```sql
-- 搜索实体并显示关联的证件信息
SELECT 
    p.id,
    p.primary_name,
    p.party_type,
    d.document_type,
    d.document_number,
    d.issuing_country
FROM ofac_parties p
LEFT JOIN ofac_party_documents d ON p.id = d.party_id
WHERE 
    to_tsvector('simple', COALESCE(p.primary_name,'')) 
        @@ plainto_tsquery('simple', 'International')
ORDER BY p.publication_date DESC
LIMIT 20;
```

### 9. 搜索实体及其关系网络

```sql
-- 搜索实体并显示其关系（作为源方）
SELECT 
    p.id,
    p.primary_name,
    p.party_type,
    pr.relationship_type,
    p2.primary_name as related_party_name,
    p2.party_type as related_party_type
FROM ofac_parties p
LEFT JOIN ofac_party_relationships pr ON p.id = pr.from_party_id
LEFT JOIN ofac_parties p2 ON pr.to_party_id = p2.id
WHERE 
    to_tsvector('simple', COALESCE(p.primary_name,'')) 
        @@ plainto_tsquery('simple', 'Corporation')
ORDER BY p.publication_date DESC
LIMIT 20;
```

## 统计查询样例

### 10. 按数据源统计搜索结果

```sql
-- 统计不同数据源的搜索结果数量
SELECT 
    data_source,
    COUNT(*) as count
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Bank')
GROUP BY data_source
ORDER BY count DESC;
```

### 11. 按实体类型统计搜索结果

```sql
-- 统计不同实体类型的搜索结果数量
SELECT 
    party_type,
    COUNT(*) as count
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Limited')
GROUP BY party_type
ORDER BY count DESC;
```

### 12. 按月份统计新增实体

```sql
-- 统计每月新增的实体数量
SELECT 
    DATE_TRUNC('month', publication_date) as month,
    data_source,
    COUNT(*) as new_parties
FROM ofac_parties
WHERE 
    publication_date >= '2025-01-01'
    AND to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Shipping')
GROUP BY month, data_source
ORDER BY month DESC, data_source;
```

## 高级搜索技巧

### 13. 模糊匹配（前缀搜索）

```sql
-- 使用 prefix:* 语法进行前缀搜索
SELECT 
    id,
    primary_name,
    party_type,
    data_source
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ to_tsquery('simple', 'Bank:*')
LIMIT 20;
```

### 14. AND/OR 逻辑搜索

```sql
-- 使用 & (AND) 和 | (OR) 运算符
-- 搜索包含 "Bank" 且包含 "International" 的实体
SELECT 
    id,
    primary_name,
    data_source
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ to_tsquery('simple', 'Bank & International')
LIMIT 20;

-- 搜索包含 "Bank" 或 "Company" 的实体
SELECT 
    id,
    primary_name,
    data_source
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ to_tsquery('simple', 'Bank | Company')
LIMIT 20;
```

### 15. 排除特定词

```sql
-- 搜索包含 "Bank" 但不包含 "Central" 的实体
SELECT 
    id,
    primary_name,
    party_type,
    data_source
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ to_tsquery('simple', 'Bank & !Central')
LIMIT 20;
```

## 性能优化建议

### 16. 使用 EXPLAIN ANALYZE 分析查询性能

```sql
-- 分析查询执行计划
EXPLAIN ANALYZE
SELECT 
    id,
    primary_name,
    ts_rank(
        to_tsvector('simple', COALESCE(primary_name,'')), 
        plainto_tsquery('simple', 'Corporation')
    ) as rank
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Corporation')
ORDER BY rank DESC
LIMIT 20;
```

### 17. 分页查询

```sql
-- 使用 OFFSET 和 LIMIT 实现分页
SELECT 
    id,
    primary_name,
    party_type,
    data_source,
    ts_rank(
        to_tsvector('simple', COALESCE(primary_name,'')), 
        plainto_tsquery('simple', 'Bank')
    ) as rank
FROM ofac_parties
WHERE 
    to_tsvector('simple', COALESCE(primary_name,'')) 
        @@ plainto_tsquery('simple', 'Bank')
ORDER BY rank DESC, publication_date DESC
LIMIT 20 OFFSET 40;  -- 第3页（每页20条）
```

## 注意事项

1. **索引使用**: 确保查询中使用的 `to_tsvector` 表达式与索引定义完全一致，否则索引可能无法生效。

2. **性能考虑**: 全文搜索比普通的 LIKE 查询快很多，但仍需合理使用 LIMIT 限制结果数量。

3. **查询语法**: `plainto_tsquery` 更宽松，适合用户输入；`to_tsquery` 更严格，支持高级语法。

4. **大小写**: 使用 'simple' 配置不进行词干处理，保留原始形式，且不区分大小写。

5. **相关性排序**: `ts_rank` 函数返回 0-1 之间的分数，分数越高表示相关性越强。

