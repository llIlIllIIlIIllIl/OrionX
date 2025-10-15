# OFAC 制裁名单系统详细说明文档

> 📚 **相关文档**: 
> - 📁 [OFAC_文件完整说明.md](./OFAC_文件完整说明.md) - OFAC所有文件的详细说明和使用指南
> - 📊 [OFAC_数据结构详解.md](./OFAC_数据结构详解.md) - 基于XSD架构的数据结构完整解析
> - 📙 [OFAC_快速参考指南.md](./OFAC_快速参考指南.md) - 5分钟快速上手指南

---

## 一、OFAC 概述

### 1.1 机构介绍

**OFAC (Office of Foreign Assets Control)** - 美国财政部外国资产控制办公室

- **职责**: 执行美国的经济和贸易制裁政策
- **目标**: 打击恐怖主义、毒品贩运、武器扩散等威胁国家安全的活动
- **权力**: 冻结资产、禁止交易、实施金融制裁
- **官网**: https://sanctionslist.ofac.treas.gov/

### 1.2 制裁名单类型

#### 主要名单

| 名单类型 | 英文名称 | 说明 | 影响范围 |
|---------|---------|------|---------|
| **SDN名单** | Specially Designated Nationals and Blocked Persons List | 特别指定国民和被封锁人员名单 | 资产冻结 + 全面交易禁止 |
| **综合制裁名单** | Consolidated Sanctions List | 整合所有制裁名单 | 根据具体子名单而定 |

#### 非SDN制裁名单（包含在综合名单中）

| 名单代码 | 名单名称 | 制裁对象 |
|---------|---------|---------|
| **FSE** | Foreign Sanctions Evaders List | 外国制裁规避者 |
| **SSI** | Sectoral Sanctions Identifications List | 行业制裁识别名单（俄罗斯金融、能源、国防） |
| **CAPTA** | CAPTA List | 代理行账户或通汇账户制裁名单 |
| **NS-CMIC** | Non-SDN Chinese Military-Industrial Complex List | 非SDN中国军工综合体企业名单 |
| **NS-MBS** | Non-SDN Menu-Based Sanctions List | 菜单式制裁名单 |
| **NPWMD** | Non-Proliferation of Weapons of Mass Destruction | 大规模杀伤性武器扩散名单 |

---

## 二、SDN名单 vs 综合制裁名单

### 2.1 SDN名单 (SDN List)

**访问地址**: https://sanctionslist.ofac.treas.gov/Home/SdnList

#### 特点
- ✅ 包含**特别指定国民**和**被封锁人员**
- ✅ 最严格的制裁措施
- ✅ **资产冻结** - 在美国管辖范围内的所有资产被冻结
- ✅ **全面交易禁止** - 美国人和企业禁止与其进行任何交易
- ✅ **50%规则适用** - 由SDN持有≥50%股权的实体自动被视为SDN

#### 制裁对象
- 恐怖组织和恐怖分子
- 毒品贩运集团
- 武器扩散者
- 网络攻击者
- 侵犯人权者
- 特定国家政府及关联实体（如朝鲜、伊朗、叙利亚等）

#### 数据更新频率
- **实时更新**: 随时可能新增或移除
- **建议检查频率**: 每日至少一次
- **重大更新**: 通常在美国东部时间工作日发布

### 2.2 综合制裁名单 (Consolidated Sanctions List)

**访问地址**: https://sanctionslist.ofac.treas.gov/Home/ConsolidatedList

#### 特点
- ✅ **全面整合** - 包含SDN名单 + 所有非SDN制裁名单
- ✅ **一站式查询** - 无需分别查询多个名单
- ✅ **不同制裁程度** - 根据具体子名单有不同的限制措施
- ✅ **更广泛覆盖** - 包含更多类型的制裁对象

#### 包含的子名单
1. **SDN List** - 全面制裁
2. **FSE List** - 制裁规避者
3. **SSI List** - 行业特定制裁
4. **CAPTA List** - 金融机构限制
5. **NS-CMIC List** - 投资限制
6. **其他专项名单** - 特定项目制裁

#### 数据更新频率
- **跟随SDN更新** - 与SDN名单同步
- **额外更新** - 非SDN名单有独立更新周期
- **建议检查频率**: 每日至少一次

### 2.3 两者区别对比

| 对比项 | SDN名单 | 综合制裁名单 |
|-------|--------|------------|
| **范围** | 仅SDN | SDN + 所有非SDN名单 |
| **制裁力度** | 最严格（资产冻结+交易禁止） | 根据子名单不同而不同 |
| **数据量** | 较小（约10,000+条目） | 较大（约20,000+条目） |
| **更新频率** | 实时 | 实时（包含所有子名单） |
| **使用场景** | 核心合规筛查 | 全面合规筛查 |
| **建议用途** | 必须筛查 | 建议全面筛查 |

---

##三、OFAC 数据文件格式

### 3.1 可用文件格式

OFAC 提供多种格式的数据文件，满足不同系统集成需求：

#### SDN 名单文件格式

> 📚 **详细文件说明**: 请参考 [OFAC_文件完整说明.md](./OFAC_文件完整说明.md) 获取所有文件的详细信息和下载策略

| 文件类型 | 文件名 | 格式 | 文件大小 | 推荐场景 |
|---------|-------|------|---------|---------|
| **增强XML** ⭐ | `SDN_ENHANCED.XML` | XML | 98.94 MB (6.06 MB ZIP) | **生产环境** ✅ |
| **高级XML** | `SDN_ADVANCED.XML` | XML | 114.59 MB (5.13 MB ZIP) | 关系图谱分析 |
| **基础XML** | `SDN.XML` | XML | 26.17 MB (2.29 MB ZIP) | 快速集成原型 |
| **CSV系列** | `SDN.CSV` 等 | CSV | 7.63 MB (4个文件) | Excel/数据库导入 |
| **固定宽度** | `SDN.FF` 等 | Fixed Width | 76.88 MB (4个文件) | 遗留系统 |
| **PDF格式** | `SDNLIST.PDF` | PDF | 可变 | 人工查阅 |

#### 综合名单文件格式

| 文件类型 | 文件名 | 格式 | 说明 |
|---------|-------|------|------|
| **综合XML** | `consolidated.xml` | XML | 包含所有制裁名单的XML文件 |
| **综合CSV** | `consolidated.csv` | CSV | CSV格式的综合名单 |

### 3.2 XML文件结构详解

#### 3.2.1 SDN.XML (基础版)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<sdnList xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <publshInformation>
        <Publish_Date>2025-10-15</Publish_Date>
        <Record_Count>10234</Record_Count>
    </publshInformation>
    
    <sdnEntry>
        <uid>12345</uid>
        <firstName>John</firstName>
        <lastName>DOE</lastName>
        <sdnType>Individual</sdnType>
        <programList>
            <program>SDGT</program>
        </programList>
        <idList>
            <id>
                <idType>Passport</idType>
                <idNumber>A1234567</idNumber>
                <idCountry>US</idCountry>
            </id>
        </idList>
    </sdnEntry>
</sdnList>
```

**主要字段**:
- `uid` - 唯一标识符
- `firstName` / `lastName` - 姓名
- `sdnType` - 类型（Individual/Entity/Vessel）
- `programList` - 制裁项目列表
- `idList` - 身份证件列表

#### 3.2.2 SDN_ADVANCED.XML (高级版)

在基础版基础上增加：

```xml
<sdnEntry>
    <uid>12345</uid>
    <firstName>John</firstName>
    <lastName>DOE</lastName>
    <sdnType>Individual</sdnType>
    
    <!-- 新增：别名 -->
    <akaList>
        <aka>
            <type>aka</type>
            <firstName>Johnny</firstName>
            <lastName>DOE</lastName>
        </aka>
    </akaList>
    
    <!-- 新增：地址 -->
    <addressList>
        <address>
            <address1>123 Main Street</address1>
            <city>New York</city>
            <country>United States</country>
            <postalCode>10001</postalCode>
        </address>
    </addressList>
    
    <!-- 新增：国籍 -->
    <nationalityList>
        <nationality>
            <country>United States</country>
        </nationality>
    </nationalityList>
    
    <!-- 新增：出生日期 -->
    <dateOfBirthList>
        <dateOfBirthItem>
            <dateOfBirth>1980-01-01</dateOfBirth>
        </dateOfBirthItem>
    </dateOfBirthList>
    
    <!-- 新增：出生地 -->
    <placeOfBirthList>
        <placeOfBirthItem>
            <placeOfBirth>New York, United States</placeOfBirth>
        </placeOfBirthItem>
    </placeOfBirthList>
</sdnEntry>
```

**新增字段**:
- `akaList` - 别名列表（也称为/曾用名）
- `addressList` - 地址列表
- `nationalityList` - 国籍列表
- `dateOfBirthList` - 出生日期列表
- `placeOfBirthList` - 出生地列表

#### 3.2.3 SDN_ENHANCED.XML (增强版) ⭐ **推荐**

在高级版基础上进一步增加：

```xml
<sdnEntry>
    <uid>12345</uid>
    <firstName>John</firstName>
    <lastName>DOE</lastName>
    <title>Mr.</title>
    <sdnType>Individual</sdnType>
    
    <!-- 完整别名信息 -->
    <akaList>
        <aka>
            <uid>12345-001</uid>
            <type>aka</type>
            <category>strong</category>
            <firstName>Johnny</firstName>
            <lastName>DOE</lastName>
        </aka>
        <aka>
            <uid>12345-002</uid>
            <type>fka</type> <!-- formerly known as -->
            <category>weak</category>
            <firstName>John</firstName>
            <lastName>SMITH</lastName>
        </aka>
    </akaList>
    
    <!-- 增强地址信息 -->
    <addressList>
        <address>
            <uid>12345-A001</uid>
            <address1>123 Main Street</address1>
            <address2>Suite 100</address2>
            <city>New York</city>
            <stateOrProvince>NY</stateOrProvince>
            <postalCode>10001</postalCode>
            <country>United States</country>
            <addressRemarks>Primary residence</addressRemarks>
        </address>
    </addressList>
    
    <!-- 国籍详细信息 -->
    <nationalityList>
        <nationality>
            <uid>12345-N001</uid>
            <country>United States</country>
            <mainEntry>true</mainEntry>
        </nationality>
    </nationalityList>
    
    <!-- 公民身份 -->
    <citizenshipList>
        <citizenship>
            <uid>12345-C001</uid>
            <country>United States</country>
            <mainEntry>true</mainEntry>
        </citizenship>
    </citizenshipList>
    
    <!-- 详细出生信息 -->
    <dateOfBirthList>
        <dateOfBirthItem>
            <uid>12345-DOB001</uid>
            <dateOfBirth>1980-01-01</dateOfBirth>
            <mainEntry>true</mainEntry>
        </dateOfBirthItem>
    </dateOfBirthList>
    
    <placeOfBirthList>
        <placeOfBirthItem>
            <uid>12345-POB001</uid>
            <placeOfBirth>New York, United States</placeOfBirth>
            <mainEntry>true</mainEntry>
        </placeOfBirthItem>
    </placeOfBirthList>
    
    <!-- 增强身份证件 -->
    <idList>
        <id>
            <uid>12345-ID001</uid>
            <idType>Passport</idType>
            <idNumber>A1234567</idNumber>
            <idCountry>United States</idCountry>
            <issueDate>2015-01-01</issueDate>
            <expirationDate>2025-01-01</expirationDate>
        </id>
    </idList>
    
    <!-- 制裁项目详情 -->
    <programList>
        <program>SDGT</program> <!-- Specially Designated Global Terrorist -->
        <program>SDNTK</program> <!-- SDN Narcotics Trafficking Kingpin -->
    </programList>
    
    <!-- 备注和说明 -->
    <remarks>
        Individual sanctioned for involvement in terrorist activities.
    </remarks>
    
    <!-- 制裁实施日期 -->
    <dateList>
        <date>
            <dateType>effectiveDate</dateType>
            <date>2020-05-15</date>
        </date>
    </dateList>
    
    <!-- 船只特定字段（如果是船只类型） -->
    <vesselInfo>
        <callSign>ABCD</callSign>
        <vesselType>Cargo</vesselType>
        <vesselFlag>Panama</vesselFlag>
        <vesselOwner>XYZ Shipping</vesselOwner>
        <tonnage>50000</tonnage>
        <grossRegisteredTonnage>50000</grossRegisteredTonnage>
    </vesselInfo>
</sdnEntry>
```

**SDN_ENHANCED 特有字段**:
- `title` - 头衔
- `category` - 别名类别（strong/weak）
- `addressRemarks` - 地址备注
- `mainEntry` - 主要条目标识
- `citizenshipList` - 公民身份（区别于国籍）
- `issueDate` / `expirationDate` - 证件签发/到期日期
- `remarks` - 详细备注
- `dateList` - 各类日期（生效日期、列入日期等）
- `vesselInfo` - 船只详细信息

### 3.3 CSV文件结构

#### SDN.CSV 主文件

```csv
ent_num,SDN_Name,SDN_Type,Program,Title,Call_Sign,Vess_type,Tonnage,GRT,Vess_flag,Vess_owner,Remarks
12345,"DOE, John",individual,SDGT,,,,,,,,"DOB 01 Jan 1980; POB New York, US; Passport A1234567 (US)"
12346,"ABC Corporation",entity,UKRAINE-EO13662,,,,,,,,"Owned by John DOE (SDN)"
```

**主要字段说明**:
- `ent_num` - 条目编号（唯一标识符）
- `SDN_Name` - 姓名（格式: "姓, 名"）
- `SDN_Type` - 类型（individual/entity/vessel）
- `Program` - 制裁项目代码
- `Title` - 头衔
- `Call_Sign` - 呼号（船只）
- `Vess_type` - 船只类型
- `Tonnage` - 吨位
- `GRT` - 总登记吨位
- `Vess_flag` - 船旗国
- `Vess_owner` - 船东
- `Remarks` - 备注（包含所有其他信息）

#### 辅助CSV文件

1. **ADD.CSV** - 地址文件
```csv
ent_num,Add_num,Address,City/State/Province,Postal_Code,Country,Add_remarks
12345,1,"123 Main Street",New York,10001,United States,Primary residence
```

2. **ALT.CSV** - 别名文件
```csv
ent_num,alt_num,alt_type,alt_name,alt_remarks
12345,1,aka,"DOE, Johnny",
12345,2,fka,"SMITH, John",Former name
```

3. **SDN_COMMENTS.CSV** - 额外备注
```csv
ent_num,remarks_ext_num,remarks
12345,1,"Additional information about sanctions"
```

### 3.4 XSD Schema 文件

> 📚 **详细架构分析**: 请参考 [OFAC_数据结构详解.md](./OFAC_数据结构详解.md) 获取完整的XSD架构解析

OFAC 提供三个级别的 XML Schema 定义文件：

| Schema 文件 | 对应 XML | 复杂度 | 主要特性 | 推荐场景 |
|------------|---------|--------|---------|---------|
| **xml.xsd** | `sdn.xml` | ⭐⭐ | 基础字段 | 简单集成 |
| **advanced_xml.xsd** | `sdn_advanced.xml` | ⭐⭐⭐⭐⭐ | 完整关系数据 | 复杂分析 |
| **ENHANCED_XML.xsd** | `sdn_enhanced.xml` | ⭐⭐⭐⭐ | 增强数据集 | **生产环境** ⭐ |

#### 3.4.1 基础XML架构 (xml.xsd)

**命名空间**: `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML`

**核心元素**:
```xml
<sdnList>
  <publshInformation>
    <Publish_Date/>
    <Record_Count/>
  </publshInformation>
  <sdnEntry>
    <uid/>                    <!-- 唯一标识符 -->
    <firstName/>              <!-- 名 (可选) -->
    <lastName/>               <!-- 姓 (必填) -->
    <sdnType/>                <!-- Individual/Entity/Vessel -->
    <programList>             <!-- 制裁项目 -->
    <idList>                  <!-- 证件列表 -->
    <akaList>                 <!-- 别名列表 -->
    <addressList>             <!-- 地址列表 -->
    <nationalityList>         <!-- 国籍列表 -->
    <citizenshipList>         <!-- 公民身份列表 -->
    <dateOfBirthList>         <!-- 出生日期列表 -->
    <placeOfBirthList>        <!-- 出生地列表 -->
    <vesselInfo>              <!-- 船只信息 (可选) -->
  </sdnEntry>
</sdnList>
```

#### 3.4.2 高级XML架构 (advanced_xml.xsd)

**命名空间**: `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML`

**核心特性**:
- ✅ **参考值集** (ReferenceValueSets) - 所有枚举类型的ID映射
- ✅ **位置数据** (Locations) - 结构化地理位置
- ✅ **证件系统** (IDRegDocuments) - 完整的证件信息
- ✅ **主体系统** (DistinctParties) - 复杂的实体关系
- ✅ **档案关系** (ProfileRelationships) - 主体间的关联
- ✅ **制裁条目** (SanctionsEntries) - 详细的制裁措施
- ✅ **条目链接** (SanctionsEntryLinks) - 条目间的关系

**主要元素结构**:
```xml
<Sanctions Version="123">
  <DateOfIssue/>
  <ReferenceValueSets>       <!-- 枚举值定义 -->
    <AliasTypeValues/>       <!-- 别名类型: aka/fka/nka -->
    <CountryValues/>         <!-- 国家列表 + ISO代码 -->
    <SanctionsProgramValues/> <!-- 制裁项目 -->
    <PartyTypeValues/>       <!-- 主体类型 -->
    <IDRegDocTypeValues/>    <!-- 证件类型 -->
    <FeatureTypeValues/>     <!-- 特征类型 -->
    <RelationTypeValues/>    <!-- 关系类型 -->
    ...
  </ReferenceValueSets>
  <Locations/>               <!-- 位置数据 -->
  <IDRegDocuments/>          <!-- 证件数据 -->
  <DistinctParties>          <!-- 不同主体 -->
    <DistinctParty>
      <Profile>              <!-- 档案 -->
        <Identity>           <!-- 身份 -->
          <Alias>            <!-- 别名 -->
            <DocumentedName/> <!-- 文档化名称 -->
          </Alias>
        </Identity>
        <Feature/>           <!-- 特征 (身高/眼睛颜色等) -->
      </Profile>
    </DistinctParty>
  </DistinctParties>
  <ProfileRelationships/>    <!-- 档案关系 -->
  <SanctionsEntries>         <!-- 制裁条目 -->
    <SanctionsEntry>
      <EntryEvent/>          <!-- 条目事件 -->
      <SanctionsMeasure/>    <!-- 制裁措施 -->
      <SupportingInfo/>      <!-- 支持信息 -->
    </SanctionsEntry>
  </SanctionsEntries>
  <SanctionsEntryLinks/>     <!-- 条目链接 -->
</Sanctions>
```

**参考值集示例**:
```xml
<!-- 国家定义 -->
<Country ID="1" ISO3="USA" ISO2="US" IS03166-3Code="840">
  United States
</Country>

<!-- 制裁项目定义 -->
<SanctionsProgram ID="1" SubsidiaryBodyID="100">
  SDGT - Specially Designated Global Terrorist
</SanctionsProgram>

<!-- 关系类型定义 -->
<RelationType ID="3" Symmetrical="true">
  Spouse
</RelationType>
```

#### 3.4.3 XSD验证实现

**基础验证**:
```python
from lxml import etree

def validate_xml_with_xsd(xml_path: str, xsd_path: str) -> bool:
    """
    使用XSD验证XML文件
    
    Args:
        xml_path: XML文件路径
        xsd_path: XSD架构文件路径
    
    Returns:
        bool: 验证是否通过
    """
    try:
        # 加载 XSD
        with open(xsd_path, 'rb') as f:
            xsd_doc = etree.parse(f)
            xsd = etree.XMLSchema(xsd_doc)
        
        # 加载 XML
        with open(xml_path, 'rb') as f:
            xml_doc = etree.parse(f)
        
        # 验证
        is_valid = xsd.validate(xml_doc)
        
        if not is_valid:
            print("验证失败，错误信息:")
            for error in xsd.error_log:
                print(f"  行 {error.line}: {error.message}")
        
        return is_valid
        
    except Exception as e:
        print(f"验证过程出错: {e}")
        return False

# 使用示例
is_valid = validate_xml_with_xsd(
    'data/sdn_enhanced.xml',
    'schemas/ENHANCED_XML.xsd'
)

if is_valid:
    print("✅ XML文件符合XSD架构")
else:
    print("❌ XML文件不符合XSD架构")
```

**高级验证 - 数据完整性检查**:
```python
def validate_advanced_xml(xml_path: str, xsd_path: str) -> Dict:
    """
    高级XML验证，包括架构验证和数据完整性检查
    """
    from lxml import etree
    
    result = {
        'schema_valid': False,
        'data_checks': [],
        'warnings': [],
        'errors': []
    }
    
    # 1. XSD架构验证
    try:
        xsd_doc = etree.parse(xsd_path)
        xsd = etree.XMLSchema(xsd_doc)
        xml_doc = etree.parse(xml_path)
        
        result['schema_valid'] = xsd.validate(xml_doc)
        
        if not result['schema_valid']:
            for error in xsd.error_log:
                result['errors'].append({
                    'type': 'schema',
                    'line': error.line,
                    'message': error.message
                })
    except Exception as e:
        result['errors'].append({
            'type': 'exception',
            'message': str(e)
        })
        return result
    
    # 2. 数据完整性检查
    root = xml_doc.getroot()
    ns = {'un': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML'}
    
    # 检查参考值完整性
    ref_values = root.find('un:ReferenceValueSets', ns)
    if ref_values is not None:
        # 收集所有定义的ID
        country_ids = {int(c.get('ID')) for c in ref_values.findall('.//un:Country', ns)}
        program_ids = {int(p.get('ID')) for p in ref_values.findall('.//un:SanctionsProgram', ns)}
        
        # 检查引用的ID是否都有定义
        for loc in root.findall('.//un:LocationCountry', ns):
            country_id = int(loc.get('CountryID'))
            if country_id not in country_ids:
                result['warnings'].append({
                    'type': 'missing_reference',
                    'message': f'CountryID {country_id} 未在ReferenceValueSets中定义'
                })
        
        result['data_checks'].append({
            'check': 'reference_integrity',
            'status': 'completed',
            'countries_defined': len(country_ids),
            'programs_defined': len(program_ids)
        })
    
    # 检查关系完整性
    profiles = {int(p.get('ID')): p for p in root.findall('.//un:Profile', ns)}
    
    for rel in root.findall('.//un:ProfileRelationship', ns):
        from_id = int(rel.get('From-ProfileID'))
        to_id = int(rel.get('To-ProfileID'))
        
        if from_id not in profiles:
            result['errors'].append({
                'type': 'broken_relationship',
                'message': f'ProfileRelationship引用了不存在的Profile: {from_id}'
            })
        
        if to_id not in profiles:
            result['errors'].append({
                'type': 'broken_relationship',
                'message': f'ProfileRelationship引用了不存在的Profile: {to_id}'
            })
    
    result['data_checks'].append({
        'check': 'relationship_integrity',
        'status': 'completed',
        'profiles_count': len(profiles)
    })
    
    return result

# 使用示例
validation_result = validate_advanced_xml(
    'data/sdn_advanced.xml',
    'schemas/advanced_xml.xsd'
)

print(f"架构验证: {'✅ 通过' if validation_result['schema_valid'] else '❌ 失败'}")
print(f"数据检查: {len(validation_result['data_checks'])} 项")
print(f"警告: {len(validation_result['warnings'])} 项")
print(f"错误: {len(validation_result['errors'])} 项")
```

#### 3.4.4 XSD架构对比

| 特性 | xml.xsd | advanced_xml.xsd | ENHANCED_XML.xsd |
|-----|---------|------------------|------------------|
| **基础字段** | ✅ | ✅ | ✅ |
| **别名系统** | 简单 | 完整（带类型和质量） | 增强 |
| **地址系统** | 简单 | 结构化Location | 增强 |
| **证件系统** | 简单列表 | 完整IDRegDocument | 增强 |
| **关系数据** | ❌ | ✅ ProfileRelationship | ✅ |
| **特征数据** | ❌ | ✅ Feature/FeatureVersion | ✅ |
| **参考值集** | ❌ | ✅ 完整枚举定义 | ✅ |
| **版本控制** | ❌ | ✅ Version/DeltaAction | ✅ |
| **制裁措施** | 简单Program | ✅ 详细SanctionsMeasure | ✅ |
| **支持文档** | ❌ | ✅ SupportingInfo | ✅ |

**选择建议**:
- 💡 **简单筛查系统** → 使用 `xml.xsd` (基础XML)
- 💡 **关系分析/图谱** → 使用 `advanced_xml.xsd` (高级XML)  
- 💡 **生产环境/完整系统** → 使用 `ENHANCED_XML.xsd` (增强XML) ⭐

---

## 四、数据下载规则

### 4.1 官方下载地址

#### SDN 名单下载

| 格式 | 下载URL | 文件大小（未压缩） | 压缩版 (ZIP) |
|------|---------|------------------|-------------|
| **增强XML** | https://sanctionslist.ofac.treas.gov/Home/SdnList (点击 SDN_ENHANCED.XML) | 98.94 MB | 6.06 MB ⭐ |
| **高级XML** | https://sanctionslist.ofac.treas.gov/Home/SdnList (点击 SDN_ADVANCED.XML) | 114.59 MB | 5.13 MB |
| **基础XML** | https://sanctionslist.ofac.treas.gov/Home/SdnList (点击 SDN.XML) | 26.17 MB | 2.29 MB |
| **CSV** | https://sanctionslist.ofac.treas.gov/Home/SdnList (点击 SDN.CSV) | 7.63 MB (4个文件合计) | - |
| **PDF** | https://sanctionslist.ofac.treas.gov/Home/SdnList (点击 SDNLIST.PDF) | 可变 | - |

> 💡 **提示**: 强烈建议下载ZIP压缩版本，可节省90%+带宽。详见 [OFAC_文件完整说明.md](./OFAC_文件完整说明.md)

#### 综合名单下载

| 格式 | 下载URL | 文件大小（约） |
|------|---------|--------------|
| **XML** | https://sanctionslist.ofac.treas.gov/Home/ConsolidatedList (点击 consolidated.xml) | 15-25 MB |

### 4.2 下载方式

#### 方式一：直接HTTP下载（推荐）

```python
import requests
import zipfile
from pathlib import Path
from datetime import datetime

def download_ofac_sdn_enhanced():
    """
    下载 SDN_ENHANCED.XML (ZIP格式)
    """
    # OFAC 官方下载地址
    url = "https://sanctionslist.ofac.treas.gov/Home/SdnList"
    
    # 实际的ZIP文件下载链接
    zip_url = "https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip"
    
    # 下载文件
    response = requests.get(zip_url, stream=True, timeout=300)
    response.raise_for_status()
    
    # 保存ZIP
    zip_path = Path(f"data/sdn_enhanced_{datetime.now().strftime('%Y%m%d')}.zip")
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(zip_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    # 解压
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(zip_path.parent)
    
    print(f"下载完成: {zip_path}")
    return zip_path

def download_consolidated_list():
    """
    下载综合制裁名单
    """
    url = "https://www.treasury.gov/ofac/downloads/consolidated/consolidated.xml"
    
    response = requests.get(url, timeout=300)
    response.raise_for_status()
    
    xml_path = Path(f"data/consolidated_{datetime.now().strftime('%Y%m%d')}.xml")
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(xml_path, 'wb') as f:
        f.write(response.content)
    
    print(f"下载完成: {xml_path}")
    return xml_path
```

#### 方式二：使用 OFAC API（如果可用）

OFAC 目前主要提供文件下载，没有公开的 REST API。建议使用文件下载方式。

### 4.3 下载频率和更新策略

#### 推荐下载策略

| 业务场景 | 下载频率 | 实施方式 |
|---------|---------|---------|
| **高风险业务** | 实时/每小时 | 设置定时任务每小时检查更新 |
| **金融机构** | 每日3-4次 | 每日 00:00, 08:00, 12:00, 18:00 下载 |
| **一般企业** | 每日1次 | 每日凌晨 02:00 下载 |
| **低风险业务** | 每周1次 | 每周一凌晨下载 |

#### 自动更新调度

```python
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import hashlib

class OFACAutoUpdater:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.last_md5 = None
    
    def check_and_update(self):
        """检查并更新OFAC数据"""
        print(f"[{datetime.now()}] 检查OFAC更新...")
        
        # 下载最新文件
        xml_path = download_ofac_sdn_enhanced()
        
        # 计算MD5
        current_md5 = self._calculate_md5(xml_path)
        
        # 检查是否有更新
        if self.last_md5 and current_md5 == self.last_md5:
            print("无更新")
            return False
        
        print(f"发现更新! 旧MD5: {self.last_md5}, 新MD5: {current_md5}")
        
        # 解析并入库
        self.parse_and_import(xml_path)
        
        # 更新MD5
        self.last_md5 = current_md5
        
        # 发送通知
        self.send_notification(f"OFAC数据已更新: {datetime.now()}")
        
        return True
    
    def _calculate_md5(self, filepath):
        """计算文件MD5"""
        md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                md5.update(chunk)
        return md5.hexdigest()
    
    def start_scheduler(self):
        """启动定时任务"""
        # 每日更新4次
        self.scheduler.add_job(
            self.check_and_update, 
            'cron', 
            hour='0,8,12,18',
            minute=0
        )
        
        self.scheduler.start()
        print("OFAC自动更新调度器已启动")

# 使用
updater = OFACAutoUpdater()
updater.start_scheduler()
```

### 4.4 数据完整性验证

#### 验证步骤

1. **文件大小检查**
```python
def validate_file_size(filepath, min_size_mb=5):
    """验证文件大小"""
    file_size = filepath.stat().st_size / (1024 * 1024)  # MB
    if file_size < min_size_mb:
        raise ValueError(f"文件过小: {file_size:.2f}MB < {min_size_mb}MB")
    print(f"✅ 文件大小验证通过: {file_size:.2f}MB")
```

2. **XML格式验证**
```python
def validate_xml_structure(xml_path):
    """验证XML结构"""
    from lxml import etree
    
    try:
        tree = etree.parse(str(xml_path))
        root = tree.getroot()
        
        # 检查根元素
        if root.tag not in ['sdnList', 'sanctionsData']:
            raise ValueError(f"无效的根元素: {root.tag}")
        
        # 检查记录数
        entries = root.findall('.//sdnEntry')
        if len(entries) == 0:
            raise ValueError("未找到任何SDN条目")
        
        print(f"✅ XML结构验证通过: 共 {len(entries)} 条记录")
        return True
        
    except etree.XMLSyntaxError as e:
        raise ValueError(f"XML语法错误: {e}")
```

3. **XSD Schema验证**
```python
def validate_with_xsd(xml_path, xsd_path):
    """使用XSD验证XML"""
    from lxml import etree
    
    xsd_doc = etree.parse(str(xsd_path))
    xsd = etree.XMLSchema(xsd_doc)
    
    xml_doc = etree.parse(str(xml_path))
    
    is_valid = xsd.validate(xml_doc)
    
    if not is_valid:
        errors = xsd.error_log
        raise ValueError(f"XSD验证失败:\n{errors}")
    
    print("✅ XSD验证通过")
    return True
```

4. **数据质量检查**
```python
def validate_data_quality(xml_path):
    """验证数据质量"""
    from lxml import etree
    
    tree = etree.parse(str(xml_path))
    root = tree.getroot()
    
    # 检查发布日期
    pub_date = root.find('.//Publish_Date')
    if pub_date is not None:
        from datetime import datetime, timedelta
        pub_datetime = datetime.strptime(pub_date.text, '%m/%d/%Y')
        if datetime.now() - pub_datetime > timedelta(days=7):
            print(f"⚠️  警告: 数据可能过期 (发布日期: {pub_date.text})")
    
    # 检查必填字段
    entries = root.findall('.//sdnEntry')
    for i, entry in enumerate(entries[:10]):  # 抽样检查前10条
        uid = entry.find('uid')
        if uid is None or not uid.text:
            raise ValueError(f"条目 {i} 缺少UID")
    
    print("✅ 数据质量检查通过")
    return True
```

---

## 五、OFAC 数据使用规则

### 5.1 核心使用规则

#### 1. **50% 规则** ⭐ 重要！

**规则内容**: 
- 如果一个实体由**一个或多个SDN**直接或间接持有 **≥50%** 的股权，该实体自动被视为SDN
- 即使该实体本身**未被列入SDN名单**

**示例**:
```
SDN: John DOE (ent_num: 12345)
  |
  └─ 持有 60% 股权
      |
      └─ ABC Corporation (未列入SDN)
          └─ 自动被视为 SDN ❌ 禁止交易
```

**实施代码**:
```python
def check_50_percent_rule(entity_id, ownership_data):
    """
    检查50%规则
    
    Args:
        entity_id: 实体ID
        ownership_data: 股权结构数据
            格式: {
                'entity_id': '123',
                'owners': [
                    {'owner_id': 'SDN-001', 'is_sdn': True, 'ownership': 60},
                    {'owner_id': 'REG-002', 'is_sdn': False, 'ownership': 40}
                ]
            }
    """
    total_sdn_ownership = 0
    
    for owner in ownership_data['owners']:
        if owner['is_sdn']:
            total_sdn_ownership += owner['ownership']
    
    if total_sdn_ownership >= 50:
        return {
            'is_blocked': True,
            'reason': f'由SDN持有{total_sdn_ownership}%股权，触发50%规则',
            'sdn_ownership': total_sdn_ownership
        }
    
    return {
        'is_blocked': False,
        'sdn_ownership': total_sdn_ownership
    }
```

#### 2. **交易禁止规则**

**禁止的交易类型**:
- ✅ 直接交易
- ✅ 间接交易（通过第三方）
- ✅ 使用美元结算的交易
- ✅ 涉及美国金融系统的交易
- ✅ 美国境内的任何交易
- ✅ 美国人参与的任何交易

**允许的例外情况**:
- ⚠️ 需要OFAC特别许可（License）
- ⚠️ 特定的人道主义援助（需申请）
- ⚠️ 符合一般许可（General License）条件

#### 3. **资产冻结规则**

**冻结范围**:
- 💰 银行账户
- 🏢 不动产
- 📄 知识产权
- 💎 有价证券
- 🚗 动产（车辆、设备等）

**冻结地域**:
- 美国境内的所有资产
- 美国人控制的境外资产
- 通过美国金融系统处理的资产

#### 4. **报告义务**

**必须报告的情况**:
1. **发现SDN匹配** - 立即报告
2. **冻结资产** - 10个工作日内报告
3. **拒绝交易** - 保留记录至少5年
4. **可疑交易** - 及时报告

**报告方式**:
```python
def report_sdn_match(match_details):
    """
    向OFAC报告SDN匹配
    
    match_details = {
        'customer_name': '...',
        'matched_sdn': '...',
        'match_score': 95,
        'transaction_details': {...},
        'action_taken': 'Transaction blocked'
    }
    """
    report = {
        'report_date': datetime.now().isoformat(),
        'institution': 'Your Institution Name',
        'contact': 'compliance@yourcompany.com',
        'match_details': match_details
    }
    
    # 发送到 OFAC
    # Email: ofac.feedback@treasury.gov
    # 或通过 OFAC 在线系统提交
    
    # 保存记录
    save_compliance_report(report)
```

### 5.2 筛查流程

#### 标准筛查流程

```mermaid
graph TD
    A[收到交易请求] --> B[提取客户信息]
    B --> C[规范化名称]
    C --> D[SDN名单筛查]
    D --> E{是否匹配?}
    E -->|是| F[计算匹配分数]
    E -->|否| G[综合名单筛查]
    F --> H{分数>阈值?}
    H -->|是| I[人工审核]
    H -->|否| G
    G --> J{是否匹配?}
    J -->|是| I
    J -->|否| K[检查50%规则]
    K --> L{触发规则?}
    L -->|是| I
    L -->|否| M[通过筛查]
    I --> N{确认为SDN?}
    N -->|是| O[冻结资产/拒绝交易]
    N -->|否| M
    O --> P[向OFAC报告]
    M --> Q[处理交易]
```

#### 实施代码

```python
class OFACScreening:
    def __init__(self, db_connection):
        self.db = db_connection
        self.match_threshold = 85  # 匹配分数阈值
    
    def screen_customer(self, customer_data):
        """
        完整的OFAC筛查流程
        
        Args:
            customer_data: {
                'name': 'John DOE',
                'dob': '1980-01-01',
                'nationality': 'US',
                'id_number': 'A1234567',
                'address': '123 Main St, New York'
            }
        """
        result = {
            'customer': customer_data,
            'screening_date': datetime.now().isoformat(),
            'matches': [],
            'risk_level': 'low',
            'recommendation': 'approve'
        }
        
        # 1. 规范化名称
        normalized_name = self.normalize_name(customer_data['name'])
        
        # 2. SDN名单筛查
        sdn_matches = self.search_sdn(normalized_name, customer_data)
        
        for match in sdn_matches:
            if match['score'] >= self.match_threshold:
                result['matches'].append({
                    'source': 'SDN',
                    'matched_name': match['sdn_name'],
                    'score': match['score'],
                    'uid': match['uid'],
                    'program': match['program']
                })
        
        # 3. 综合名单筛查
        consolidated_matches = self.search_consolidated(normalized_name, customer_data)
        
        for match in consolidated_matches:
            if match['score'] >= self.match_threshold:
                result['matches'].append({
                    'source': 'Consolidated',
                    'list_type': match['list_type'],
                    'matched_name': match['name'],
                    'score': match['score']
                })
        
        # 4. 50%规则检查
        if 'entity_id' in customer_data:
            ownership_check = self.check_ownership(customer_data['entity_id'])
            if ownership_check['is_blocked']:
                result['matches'].append({
                    'source': '50% Rule',
                    'reason': ownership_check['reason'],
                    'sdn_ownership': ownership_check['sdn_ownership']
                })
        
        # 5. 确定风险等级和建议
        if result['matches']:
            max_score = max([m['score'] for m in result['matches'] if 'score' in m] or [0])
            
            if max_score >= 95 or any(m['source'] == '50% Rule' for m in result['matches']):
                result['risk_level'] = 'critical'
                result['recommendation'] = 'block'
            elif max_score >= 90:
                result['risk_level'] = 'high'
                result['recommendation'] = 'manual_review'
            else:
                result['risk_level'] = 'medium'
                result['recommendation'] = 'enhanced_due_diligence'
        
        # 6. 记录筛查结果
        self.save_screening_result(result)
        
        # 7. 如果需要阻止，发送报告
        if result['recommendation'] == 'block':
            self.report_to_ofac(result)
        
        return result
    
    def normalize_name(self, name):
        """名称规范化"""
        # 转大写
        name = name.upper()
        # 移除标点
        name = re.sub(r'[^\w\s]', '', name)
        # 移除多余空格
        name = ' '.join(name.split())
        return name
    
    def search_sdn(self, name, customer_data):
        """搜索SDN名单"""
        query = """
            SELECT 
                uid,
                full_name,
                program,
                dob,
                nationality
            FROM sanctions_list
            WHERE source = 'OFAC'
              AND list_type = 'SDN'
        """
        
        sdn_entries = self.db.execute(query).fetchall()
        matches = []
        
        for entry in sdn_entries:
            score = self.calculate_match_score(name, entry['full_name'], customer_data, entry)
            if score > 0:
                matches.append({
                    'uid': entry['uid'],
                    'sdn_name': entry['full_name'],
                    'score': score,
                    'program': entry['program']
                })
        
        # 按分数排序
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches[:10]  # 返回前10个匹配
    
    def calculate_match_score(self, customer_name, sdn_name, customer_data, sdn_data):
        """计算匹配分数"""
        from fuzzywuzzy import fuzz
        
        score = 0
        
        # 名称匹配 (60%权重)
        name_score = fuzz.ratio(customer_name, sdn_name)
        score += name_score * 0.6
        
        # 出生日期匹配 (20%权重)
        if customer_data.get('dob') and sdn_data.get('dob'):
            if customer_data['dob'] == sdn_data['dob']:
                score += 20
        
        # 国籍匹配 (10%权重)
        if customer_data.get('nationality') and sdn_data.get('nationality'):
            if customer_data['nationality'] in sdn_data['nationality']:
                score += 10
        
        # 证件号匹配 (10%权重)
        if customer_data.get('id_number') and sdn_data.get('id_numbers'):
            if customer_data['id_number'] in sdn_data['id_numbers']:
                score += 10
        
        return min(score, 100)
```

### 5.3 匹配算法选择

#### 推荐的多层匹配策略

| 层级 | 算法 | 阈值 | 权重 | 说明 |
|-----|------|------|------|------|
| **L1** | 精确匹配 | 100% | 1.0 | 完全相同 |
| **L2** | Levenshtein距离 | ≥90% | 0.9 | 编辑距离 ≤ 3 |
| **L3** | Token-based | ≥85% | 0.8 | 词组匹配 |
| **L4** | Fuzzy Match | ≥80% | 0.7 | 模糊匹配 |
| **L5** | Phonetic | ≥75% | 0.6 | 语音匹配（Soundex/Metaphone） |

#### 特殊字符处理

```python
def normalize_for_matching(name):
    """为匹配准备的名称规范化"""
    
    # 1. 转大写
    name = name.upper()
    
    # 2. 替换常见变体
    replacements = {
        'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
        'Ñ': 'N',
        '&': 'AND',
        '.': '',
        ',': '',
        '-': ' ',
        "'": ''
    }
    
    for old, new in replacements.items():
        name = name.replace(old, new)
    
    # 3. 移除公司后缀
    company_suffixes = [
        'INC', 'CORP', 'LLC', 'LTD', 'LIMITED', 'CO',
        'CORPORATION', 'COMPANY', 'INCORPORATED'
    ]
    
    for suffix in company_suffixes:
        name = re.sub(rf'\b{suffix}\b', '', name)
    
    # 4. 规范空格
    name = ' '.join(name.split())
    
    return name.strip()
```

### 5.4 合规最佳实践

#### 1. **定期重新筛查**

```python
# 客户定期筛查策略
RESCREENING_SCHEDULE = {
    'high_risk': 'daily',      # 高风险客户每日筛查
    'medium_risk': 'weekly',   # 中风险客户每周筛查
    'low_risk': 'monthly',     # 低风险客户每月筛查
    'dormant': 'quarterly'     # 休眠客户每季度筛查
}

def schedule_periodic_screening():
    """安排定期筛查"""
    from apscheduler.schedulers.background import BackgroundScheduler
    
    scheduler = BackgroundScheduler()
    
    # 每日筛查高风险客户
    scheduler.add_job(
        screen_high_risk_customers,
        'cron',
        hour=2,
        minute=0
    )
    
    # 每周筛查中风险客户
    scheduler.add_job(
        screen_medium_risk_customers,
        'cron',
        day_of_week='mon',
        hour=2,
        minute=30
    )
    
    scheduler.start()
```

#### 2. **误报管理**

```python
class FalsePositiveManager:
    """误报管理"""
    
    def __init__(self, db):
        self.db = db
    
    def add_false_positive(self, customer_id, sdn_uid, reason, reviewed_by):
        """添加误报记录"""
        self.db.execute("""
            INSERT INTO false_positives 
            (customer_id, sdn_uid, reason, reviewed_by, review_date)
            VALUES (?, ?, ?, ?, ?)
        """, [customer_id, sdn_uid, reason, reviewed_by, datetime.now()])
        
        # 下次筛查时自动跳过此匹配
    
    def is_known_false_positive(self, customer_id, sdn_uid):
        """检查是否为已知误报"""
        result = self.db.execute("""
            SELECT COUNT(*) FROM false_positives
            WHERE customer_id = ? AND sdn_uid = ?
        """, [customer_id, sdn_uid]).fetchone()
        
        return result[0] > 0
```

#### 3. **审计追踪**

```python
def log_screening_action(action_type, user, details):
    """记录筛查操作审计日志"""
    audit_log = {
        'timestamp': datetime.now().isoformat(),
        'action_type': action_type,  # 'screen', 'approve', 'block', 'review'
        'user_id': user['id'],
        'user_name': user['name'],
        'details': details,
        'ip_address': get_client_ip(),
        'session_id': get_session_id()
    }
    
    # 保存到审计日志表
    save_audit_log(audit_log)
    
    # 同时记录到日志文件
    logger.info(f"OFAC Screening: {action_type} by {user['name']}", extra=audit_log)
```

#### 4. **员工培训要求**

- ✅ 所有相关员工必须接受OFAC合规培训
- ✅ 每年至少1次合规培训更新
- ✅ 保留培训记录至少5年
- ✅ 高级管理层定期审查合规程序

---

## 六、制裁项目代码说明

### 6.1 常见制裁项目代码

| 代码 | 全称 | 中文名称 | 目标 |
|------|------|---------|------|
| **SDGT** | Specially Designated Global Terrorist | 特别指定全球恐怖分子 | 恐怖组织和个人 |
| **SDNTK** | Specially Designated Narcotics Trafficking Kingpin | 特别指定毒品贩运头目 | 毒品贩运 |
| **UKRAINE-EO13662** | Ukraine-Related Sanctions (Executive Order 13662) | 乌克兰相关制裁 | 俄罗斯/乌克兰危机 |
| **IRAN** | Iran Sanctions | 伊朗制裁 | 伊朗政府及关联实体 |
| **SYRIA** | Syria Sanctions | 叙利亚制裁 | 叙利亚政府 |
| **CUBA** | Cuba Sanctions | 古巴制裁 | 古巴政府 |
| **DPRK** | Democratic People's Republic of Korea (North Korea) | 朝鲜制裁 | 朝鲜政府及核项目 |
| **VENEZUELA** | Venezuela Sanctions | 委内瑞拉制裁 | 委内瑞拉政府 |
| **CYBER2** | Cyber-Related Sanctions | 网络攻击相关制裁 | 网络攻击者 |
| **MAGNIT** | Global Magnitsky Sanctions | 全球马格尼茨基制裁 | 侵犯人权者 |

### 6.2 实体类型说明

| 类型 | 英文 | 说明 | 示例 |
|-----|------|------|------|
| **individual** | Individual | 个人 | John DOE |
| **entity** | Entity | 实体/公司 | ABC Corporation |
| **vessel** | Vessel | 船只 | MT EXAMPLE (IMO: 1234567) |
| **aircraft** | Aircraft | 飞机 | N12345 |

---

## 七、常见问题（FAQ）

### Q1: 多久需要更新一次OFAC数据？

**A**: 
- **最低要求**: 每日至少1次
- **推荐**: 高风险业务每日3-4次
- **实时业务**: 每小时检查更新

### Q2: 如何处理同名但不是SDN的情况？

**A**: 
1. 进行**多维度匹配** - 不仅匹配名称，还要匹配：
   - 出生日期
   - 国籍
   - 证件号
   - 地址
2. 设置合理的**匹配阈值** (建议85-90%)
3. **人工审核**高分匹配(>90%)
4. 建立**误报白名单**

### Q3: 50%规则如何实施？

**A**:
1. 收集客户的**完整股权结构**
2. 追溯至**最终受益所有人(UBO)**
3. 检查UBO是否为SDN
4. 计算SDN的**直接+间接持股比例**
5. 如果≥50%，视为SDN

### Q4: 如果客户在非SDN名单（如SSI）上，可以交易吗？

**A**:
- **取决于具体名单和交易类型**
- **SSI (行业制裁)**: 仅限制特定行业的特定交易
- **FSE (制裁规避者)**: 有特定限制
- **建议**: 咨询法律顾问，可能需要OFAC许可

### Q5: 筛查到SDN后应该怎么办？

**A**:
1. **立即停止交易**
2. **冻结相关资产**（如适用）
3. **10个工作日内向OFAC报告**
   - Email: OFAC.Feedback@treasury.gov
4. **保留所有记录**（至少5年）
5. **咨询法律顾问**

### Q6: OFAC制裁的域外适用性是什么？

**A**:
OFAC制裁适用于：
- ✅ 所有**美国人**（公民、永久居民）
- ✅ 所有在**美国境内**的交易
- ✅ 所有涉及**美国金融系统**的交易
- ✅ 所有使用**美元**的交易（即使在美国境外）
- ✅ 美国公司的**海外分支机构**

**即使您不是美国公司，如果交易涉及以上任何一项，仍需遵守OFAC规定。**

### Q7: 如何申请OFAC许可？

**A**:
1. 访问OFAC官网许可申请页面
2. 下载并填写**许可申请表**
3. 提供**详细的交易信息**和**合理理由**
4. 通过邮件或在线系统提交
5. 等待审批（通常需要数周到数月）

**注意**: 在获得许可前，不得进行交易。

---

## 八、技术实现参考

### 8.1 完整的数据处理流程

```python
# src/ofac_complete_workflow.py

import requests
import zipfile
from lxml import etree
from pathlib import Path
from datetime import datetime
import duckdb
from loguru import logger

class OFACDataPipeline:
    """OFAC数据处理完整流程"""
    
    def __init__(self, config):
        self.config = config
        self.db = duckdb.connect(config['db_path'])
        self.data_dir = Path(config['data_dir'])
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def run_pipeline(self):
        """运行完整数据处理流程"""
        logger.info("=" * 50)
        logger.info("OFAC数据处理流程开始")
        logger.info("=" * 50)
        
        # 1. 下载数据
        logger.info("步骤 1/5: 下载OFAC数据")
        xml_path = self.download_sdn_enhanced()
        
        # 2. 验证数据
        logger.info("步骤 2/5: 验证数据完整性")
        self.validate_data(xml_path)
        
        # 3. 解析数据
        logger.info("步骤 3/5: 解析XML数据")
        parsed_data = self.parse_xml(xml_path)
        
        # 4. 导入数据库
        logger.info("步骤 4/5: 导入数据库")
        self.import_to_database(parsed_data)
        
        # 5. 生成报告
        logger.info("步骤 5/5: 生成处理报告")
        report = self.generate_report(parsed_data)
        
        logger.info("=" * 50)
        logger.info("OFAC数据处理流程完成")
        logger.info(f"共处理 {report['total_entries']} 条记录")
        logger.info("=" * 50)
        
        return report
    
    def download_sdn_enhanced(self):
        """下载SDN_ENHANCED.XML"""
        url = "https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip"
        
        logger.info(f"从 {url} 下载...")
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
        
        # 保存ZIP
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_path = self.data_dir / f"sdn_enhanced_{timestamp}.zip"
        
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"下载完成: {zip_path} ({zip_path.stat().st_size / 1024 / 1024:.2f} MB)")
        
        # 解压
        extract_dir = self.data_dir / f"sdn_{timestamp}"
        extract_dir.mkdir(exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # 查找XML文件
        xml_files = list(extract_dir.glob('*.xml'))
        if not xml_files:
            raise FileNotFoundError("未找到XML文件")
        
        xml_path = xml_files[0]
        logger.info(f"解压完成: {xml_path}")
        
        return xml_path
    
    def validate_data(self, xml_path):
        """验证数据"""
        # 文件大小检查
        file_size_mb = xml_path.stat().st_size / 1024 / 1024
        if file_size_mb < 5:
            raise ValueError(f"文件过小: {file_size_mb:.2f} MB")
        logger.info(f"✅ 文件大小: {file_size_mb:.2f} MB")
        
        # XML结构检查
        tree = etree.parse(str(xml_path))
        root = tree.getroot()
        entries = root.findall('.//sdnEntry')
        
        if len(entries) == 0:
            raise ValueError("未找到SDN条目")
        logger.info(f"✅ 找到 {len(entries)} 条SDN记录")
        
        return True
    
    def parse_xml(self, xml_path):
        """解析XML"""
        tree = etree.parse(str(xml_path))
        root = tree.getroot()
        
        # 提取发布信息
        pub_info = {}
        pub_date = root.find('.//Publish_Date')
        if pub_date is not None:
            pub_info['publish_date'] = pub_date.text
        
        record_count = root.find('.//Record_Count')
        if record_count is not None:
            pub_info['record_count'] = int(record_count.text)
        
        # 解析SDN条目
        entries = []
        for sdn_entry in root.findall('.//sdnEntry'):
            entry = self.parse_sdn_entry(sdn_entry)
            entries.append(entry)
        
        logger.info(f"解析完成: {len(entries)} 条记录")
        
        return {
            'publish_info': pub_info,
            'entries': entries
        }
    
    def parse_sdn_entry(self, sdn_entry):
        """解析单个SDN条目"""
        entry = {}
        
        # 基础字段
        entry['uid'] = self.get_text(sdn_entry, 'uid')
        entry['first_name'] = self.get_text(sdn_entry, 'firstName')
        entry['last_name'] = self.get_text(sdn_entry, 'lastName')
        entry['title'] = self.get_text(sdn_entry, 'title')
        entry['sdn_type'] = self.get_text(sdn_entry, 'sdnType')
        
        # 制裁项目
        programs = [p.text for p in sdn_entry.findall('.//program')]
        entry['programs'] = programs
        
        # 别名
        aliases = []
        for aka in sdn_entry.findall('.//aka'):
            aliases.append({
                'type': self.get_text(aka, 'type'),
                'category': self.get_text(aka, 'category'),
                'first_name': self.get_text(aka, 'firstName'),
                'last_name': self.get_text(aka, 'lastName')
            })
        entry['aliases'] = aliases
        
        # 地址
        addresses = []
        for addr in sdn_entry.findall('.//address'):
            addresses.append({
                'address1': self.get_text(addr, 'address1'),
                'city': self.get_text(addr, 'city'),
                'country': self.get_text(addr, 'country'),
                'postal_code': self.get_text(addr, 'postalCode')
            })
        entry['addresses'] = addresses
        
        # 国籍
        nationalities = [n.text for n in sdn_entry.findall('.//nationality/country')]
        entry['nationalities'] = nationalities
        
        # 出生日期
        dobs = [dob.text for dob in sdn_entry.findall('.//dateOfBirth')]
        entry['dates_of_birth'] = dobs
        
        # 证件
        ids = []
        for id_elem in sdn_entry.findall('.//id'):
            ids.append({
                'type': self.get_text(id_elem, 'idType'),
                'number': self.get_text(id_elem, 'idNumber'),
                'country': self.get_text(id_elem, 'idCountry')
            })
        entry['ids'] = ids
        
        # 备注
        entry['remarks'] = self.get_text(sdn_entry, 'remarks')
        
        return entry
    
    def get_text(self, element, tag):
        """安全获取元素文本"""
        child = element.find(tag)
        return child.text if child is not None and child.text else ''
    
    def import_to_database(self, parsed_data):
        """导入数据库"""
        # 清空旧数据
        self.db.execute("DELETE FROM sanctions_list WHERE source = 'OFAC'")
        
        # 插入新数据
        for entry in parsed_data['entries']:
            self.db.execute("""
                INSERT INTO sanctions_list (
                    entry_id, source, entity_type, full_name,
                    alias_names, nationalities, programs, remarks,
                    last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                entry['uid'],
                'OFAC',
                entry['sdn_type'],
                f"{entry['first_name']} {entry['last_name']}".strip(),
                [a['first_name'] + ' ' + a['last_name'] for a in entry['aliases']],
                entry['nationalities'],
                entry['programs'],
                entry['remarks'],
                datetime.now()
            ])
        
        logger.info(f"导入完成: {len(parsed_data['entries'])} 条记录")
    
    def generate_report(self, parsed_data):
        """生成处理报告"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'publish_date': parsed_data['publish_info'].get('publish_date'),
            'total_entries': len(parsed_data['entries']),
            'by_type': {},
            'by_program': {}
        }
        
        # 按类型统计
        for entry in parsed_data['entries']:
            sdn_type = entry['sdn_type']
            report['by_type'][sdn_type] = report['by_type'].get(sdn_type, 0) + 1
        
        # 按项目统计
        for entry in parsed_data['entries']:
            for program in entry['programs']:
                report['by_program'][program] = report['by_program'].get(program, 0) + 1
        
        # 保存报告
        report_path = self.data_dir / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        import json
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"报告已保存: {report_path}")
        
        return report

# 使用示例
if __name__ == '__main__':
    config = {
        'db_path': 'data/ofac.duckdb',
        'data_dir': 'data/ofac'
    }
    
    pipeline = OFACDataPipeline(config)
    report = pipeline.run_pipeline()
    
    print("\n" + "=" * 50)
    print("处理报告:")
    print(f"发布日期: {report['publish_date']}")
    print(f"总记录数: {report['total_entries']}")
    print("\n按类型分布:")
    for sdn_type, count in report['by_type'].items():
        print(f"  {sdn_type}: {count}")
    print("\n按项目分布 (Top 5):")
    sorted_programs = sorted(report['by_program'].items(), key=lambda x: x[1], reverse=True)
    for program, count in sorted_programs[:5]:
        print(f"  {program}: {count}")
    print("=" * 50)
```

---

## 九、合规检查清单

### 9.1 系统实施检查清单

- [ ] **数据获取**
  - [ ] 设置自动下载OFAC数据
  - [ ] 配置每日至少1次更新
  - [ ] 实现数据完整性验证
  - [ ] 保留历史版本记录

- [ ] **筛查功能**
  - [ ] 实现客户入职筛查
  - [ ] 实现交易实时筛查
  - [ ] 实现定期重新筛查
  - [ ] 支持多维度匹配（姓名、DOB、国籍、证件）
  - [ ] 实施50%规则检查

- [ ] **匹配算法**
  - [ ] 精确匹配
  - [ ] 模糊匹配（Levenshtein）
  - [ ] 语音匹配（Soundex/Metaphone）
  - [ ] Token-based匹配
  - [ ] 配置合理阈值（建议85-90%）

- [ ] **工作流程**
  - [ ] 高分匹配人工审核流程
  - [ ] 误报管理机制
  - [ ] 资产冻结流程
  - [ ] 交易拒绝流程
  - [ ] OFAC报告流程

- [ ] **审计合规**
  - [ ] 所有筛查操作记录审计日志
  - [ ] 保留记录至少5年
  - [ ] 定期生成合规报告
  - [ ] 员工培训记录

- [ ] **系统性能**
  - [ ] 筛查响应时间 < 2秒
  - [ ] 支持批量筛查
  - [ ] 数据库索引优化
  - [ ] 定期性能测试

### 9.2 合规测试清单

- [ ] **功能测试**
  - [ ] 精确匹配测试
  - [ ] 模糊匹配测试
  - [ ] 50%规则测试
  - [ ] 误报处理测试
  - [ ] 报告生成测试

- [ ] **数据测试**
  - [ ] 数据完整性测试
  - [ ] 数据更新测试
  - [ ] 历史数据查询测试

- [ ] **性能测试**
  - [ ] 单笔筛查性能测试
  - [ ] 批量筛查性能测试
  - [ ] 并发筛查测试
  - [ ] 大数据量测试

- [ ] **合规测试**
  - [ ] 已知SDN匹配测试
  - [ ] 审计日志测试
  - [ ] 权限控制测试
  - [ ] 报告准确性测试

---

## 十、参考资源

### 10.1 官方资源

| 资源 | 链接 | 说明 |
|------|------|------|
| **OFAC官网** | https://ofac.treasury.gov/ | OFAC主页 |
| **SDN搜索** | https://sanctionslist.ofac.treas.gov/ | 在线搜索工具 |
| **制裁项目** | https://ofac.treasury.gov/sanctions-programs-and-country-information | 制裁项目说明 |
| **合规指南** | https://ofac.treasury.gov/compliance-and-enforcement | 合规要求 |
| **FAQ** | https://ofac.treasury.gov/faqs | 常见问题 |

### 10.2 技术文档

- **DAT_SPEC.TXT** - 字段规范文档
- **ENHANCED_XML.xsd** - XML Schema定义
- **OFAC Civil Penalties** - 处罚案例

### 10.3 联系方式

- **Email**: OFAC.Feedback@treasury.gov
- **热线**: 1-800-540-6322
- **传真**: 202-622-1657

---

## 十一、更新日志

| 版本 | 日期 | 更新内容 |
|------|------|---------|
| v1.0 | 2025-10-15 | 初始版本，完整的OFAC说明文档 |

---

**文档结束**

此文档提供了OFAC制裁名单系统的完整技术说明，包括数据格式、获取规则、使用规则和技术实现方案。建议定期查看OFAC官网获取最新更新。

