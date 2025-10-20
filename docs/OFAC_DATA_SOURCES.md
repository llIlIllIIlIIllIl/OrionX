# OFAC 数据源完整列表

> **最后更新**: 2025/10/14  
> **官方网站**: https://sanctionslistservice.ofac.treas.gov/

## 📊 数据文件

### XML 格式

| 文件名 | 大小 | 格式 | 推荐 | 下载地址 | 说明 |
|--------|------|------|------|----------|------|
| SDN_ENHANCED.ZIP | 6.06 MB | ZIP | ✅ | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.ZIP) | **推荐使用**：符合增强数据标准的SDN列表压缩版本 |
| SDN_ENHANCED.XML | 98.94 MB | XML | - | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.XML) | SDN Enhanced未压缩版本 |
| SDN_ADVANCED.ZIP | 5.13 MB | ZIP | - | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.ZIP) | 符合OFAC高级数据标准的SDN列表 |
| SDN_ADVANCED.XML | 114.59 MB | XML | - | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML) | SDN Advanced未压缩版本 |
| SDN.XML | 26.17 MB | XML | - | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.XML) | SDN列表基础XML版本 |
| SDN_XML.ZIP | 2.29 MB | ZIP | - | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_XML.ZIP) | SDN.XML文件的压缩版本 |

### CSV 格式

| 文件名 | 大小 | 下载地址 | 说明 |
|--------|------|----------|------|
| SDN.CSV | 5.06 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV) | 逗号分隔的主要SDN名称 |
| ADD.CSV | 1.54 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADD.CSV) | 逗号分隔的SDN地址 |
| ALT.CSV | 1.00 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV) | 逗号分隔的别名 |
| SDN_COMMENTS.CSV | 27.46 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_COMMENTS.CSV) | 包含备注数据的逗号分隔文件 |

### 固定宽度格式 (FF)

| 文件名 | 大小 | 下载地址 | 说明 |
|--------|------|----------|------|
| SDN.FF | 35.13 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.FF) | 固定宽度的主要SDN名称 |
| ADD.FF | 30.59 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADD.FF) | 固定宽度的SDN地址 |
| ALT.FF | 11.06 MB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.FF) | 固定宽度的别名 |
| SDN_COMMENTS.FF | 101.67 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_COMMENTS.FF) | 包含备注数据的固定宽度文件 |

## 📄 PDF 文档

| 文件名 | 下载地址 | 说明 |
|--------|----------|------|
| SDNLIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/sdnlist.pdf) | 完整的特别指定国民名单（PDF格式） |
| SDNNEW25.PDF | [下载](https://www.treasury.gov/ofac/downloads/sdnnew25.pdf) | 特别指定国民名单变更（PDF格式） |

## 📐 技术文档

| 文件名 | 下载地址 | 说明 |
|--------|----------|------|
| ENHANCED_XML.xsd | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ENHANCED_XML.xsd) | SDN Enhanced XML架构文件 |
| ADVANCED_XML.xsd | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML.xsd) | SDN Advanced XML架构文件 |
| XML.xsd | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML.xsd) | SDN基础XML架构文件 |
| DAT_SPEC.TXT | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/DAT_SPEC.TXT) | 固定宽度和CSV数据文件的数据规范 |

## 🔧 OrionX 系统使用的数据源

当前系统默认使用 **SDN_ENHANCED.ZIP**，原因：

- ✅ **文件最小**：仅 6.06 MB，下载速度快
- ✅ **数据最全**：包含增强数据标准的完整信息
- ✅ **格式优化**：压缩格式，节省带宽和存储
- ✅ **结构完整**：包含所有别名、地址、ID等关联数据

## 📝 配置说明

在 `config/config.yaml` 中配置数据源：

```yaml
ofac:
  data_sources:
    sdn_enhanced:
      name: "SDN Enhanced ZIP"
      url: "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.ZIP"
      format: "zip"
      xsd_schema: "schemas/ENHANCED_XML.xsd"
      recommended: true
```

## 📋 综合制裁名单 (Consolidated Sanctions List)

### XML 格式

| 文件名 | 大小 | 格式 | 下载地址 | 说明 |
|--------|------|------|----------|------|
| CONS_ENHANCED.ZIP | 195.17 KB | ZIP | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ENHANCED.ZIP) | 综合制裁名单 - Enhanced增强版压缩文件 |
| CONS_ENHANCED.XML | 3.34 MB | XML | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ENHANCED.XML) | 综合制裁名单 - Enhanced增强版XML |
| CONS_ADVANCED.ZIP | 171.78 KB | ZIP | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADVANCED.ZIP) | 综合制裁名单 - Advanced高级版压缩文件 |
| CONS_ADVANCED.XML | 3.90 MB | XML | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADVANCED.XML) | 综合制裁名单 - Advanced高级版XML |
| CONSOLIDATED.XML | 948.63 KB | XML | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONSOLIDATED.XML) | 综合制裁名单 - 基础版XML |
| CONSOLIDATED.ZIP | 76.27 KB | ZIP | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONSOLIDATED.ZIP) | 综合制裁名单 - 基础版压缩文件 |

### CSV 格式

| 文件名 | 大小 | 下载地址 | 说明 |
|--------|------|----------|------|
| CONS_PRIM.CSV | 231.45 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_PRIM.CSV) | 综合制裁名单主要条目CSV |
| CONS_ADD.CSV | 43.50 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADD.CSV) | 综合制裁名单地址CSV |
| CONS_ALT.CSV | 65.80 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ALT.CSV) | 综合制裁名单别名CSV |
| CONS_COMMENTS.CSV | 2.69 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_COMMENTS.CSV) | 综合制裁名单备注CSV |

### 固定宽度格式 (FF)

| 文件名 | 大小 | 下载地址 | 说明 |
|--------|------|----------|------|
| CONS_PRIM.FF | 873.46 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_PRIM.FF) | 综合制裁名单主要条目FF |
| CONS_ADD.FF | 747.40 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADD.FF) | 综合制裁名单地址FF |
| CONS_ALT.FF | 603.79 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ALT.FF) | 综合制裁名单别名FF |
| CONS_COMMENTS.FF | 39.18 KB | [下载](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_COMMENTS.FF) | 综合制裁名单备注FF |

## 📑 其他制裁名单 PDF

| 文件名 | 下载地址 | 说明 |
|--------|----------|------|
| SSILIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/ssi/ssilist.pdf) | 部门制裁识别名单 (Sectoral Sanctions Identifications) |
| FSELIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/fse/fselist.pdf) | 外国制裁规避者名单 (Foreign Sanctions Evaders) |
| PLC_LIST.PDF | [下载](https://ofac.treasury.gov/media/10411/download?inline) | 巴勒斯坦立法委员会名单 |
| CAPTALIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/capta/captalist.pdf) | 代理账户或转付账户制裁名单 |
| MBSLIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/mbs/mbslist.pdf) | 军事最终用户名单 (Military End User List) |
| NSCMICLIST.PDF | [下载](https://www.treasury.gov/ofac/downloads/ccmc/nscmiclist.pdf) | 非SDN中国军工复合体公司名单 |

## 🔗 相关链接

- [OFAC 官方网站](https://sanctionslistservice.ofac.treas.gov/)
- [OFAC SDN List](https://home.treasury.gov/policy-issues/financial-sanctions/specially-designated-nationals-list-data-formats-data-schemas)
- [OFAC Consolidated List](https://sanctionslistservice.ofac.treas.gov/api/)
- [OFAC API 文档](https://sanctionslistservice.ofac.treas.gov/api/)
- [本次导入审计报告](./OFAC_IMPORT_AUDIT_2025-10-15.md)

## ⚠️ 重要提示

1. **数据更新频率**: OFAC 数据通常每日更新，建议定期自动下载
2. **数据验证**: 下载后需使用 MD5/SHA 校验和 XSD Schema 验证
3. **合规要求**: 金融机构需每日更新制裁名单以符合合规要求
4. **存储备份**: 建议保留历史版本用于审计追溯

## 📊 数据统计

### SDN 特别指定国民名单
- **XML文件**: 6 个 (ZIP: 3, XML: 3)
- **CSV文件**: 4 个
- **FF文件**: 4 个
- **PDF文件**: 2 个
- **推荐**: SDN_ENHANCED.ZIP (6.06 MB)

### Consolidated 综合制裁名单
- **XML文件**: 6 个 (ZIP: 3, XML: 3)
- **CSV文件**: 4 个
- **FF文件**: 4 个

### 技术文档
- **XSD架构**: 3 个
- **数据规范**: 1 个 (DAT_SPEC.TXT)

### 其他制裁名单
- **PDF文件**: 6 个

**总计**: 40+ 个可下载文件  
**最大文件**: SDN_ADVANCED.XML (114.59 MB)  
**最小文件**: CONS_COMMENTS.CSV (2.69 KB)

