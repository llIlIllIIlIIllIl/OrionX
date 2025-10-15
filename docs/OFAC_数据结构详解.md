# OFAC 数据结构详细解析

> 📊 基于官方XSD架构和数据规范的完整技术文档

> 📚 **相关文档**: 
> - 📁 [OFAC_文件完整说明.md](./OFAC_文件完整说明.md) - 所有文件的详细说明、下载策略和处理流程
> - 📖 [OFAC_详细说明文档.md](./OFAC_详细说明文档.md) - OFAC制裁系统的全面技术说明
> - 📙 [OFAC_快速参考指南.md](./OFAC_快速参考指南.md) - 快速上手参考

---

## 目录

- [一、OFAC文件格式概览](#一ofac文件格式概览)
- [二、XML格式详解](#二xml格式详解)
- [三、CSV/FF格式详解](#三csvff格式详解)
- [四、字段映射关系](#四字段映射关系)
- [五、数据解析实现](#五数据解析实现)

---

## 一、OFAC文件格式概览

> 📊 **实际文件数据** (OFAC官网, 更新: 2025-10-14)

### 1.1 三种主要格式对比

| 格式类型 | 文件名 | 文件大小 | 压缩版 | 压缩率 | 架构文件 | 推荐场景 |
|---------|--------|---------|--------|--------|---------|---------|
| **增强XML** ⭐ | `SDN_ENHANCED.XML` | 98.94 MB | 6.06 MB | 93.9% | `ENHANCED_XML.xsd` | **生产环境** ✅ |
| **高级XML** | `SDN_ADVANCED.XML` | 114.59 MB | 5.13 MB | 95.5% | `ADVANCED_XML.xsd` | 关系图谱分析 |
| **基础XML** | `SDN.XML` | 26.17 MB | 2.29 MB | 91.2% | `XML.xsd` | 快速集成原型 |
| **CSV系列** | `SDN.CSV` 等 | 7.63 MB | - | - | `DAT_SPEC.TXT` | 数据库导入 |
| **固定宽度** | `SDN.FF` 等 | 76.88 MB | - | - | `DAT_SPEC.TXT` | 遗留系统 |

**下载建议**:
- 🚀 **带宽优化**: 始终下载ZIP压缩版，节省90%+带宽
- 💾 **存储优化**: 保留ZIP文件用于归档，解压XML用于处理
- 🔄 **更新频率**: 高风险业务每日4次，一般业务每日1-2次

### 1.2 文件组成结构详情

```
OFAC SDN List 数据包 (2025-10-14)
├── 📦 XML格式系列
│   ├── SDN_ENHANCED.XML (98.94 MB) ⭐
│   │   └── SDN_ENHANCED.ZIP (6.06 MB) - 压缩率 93.9%
│   ├── SDN_ADVANCED.XML (114.59 MB)
│   │   └── SDN_ADVANCED.ZIP (5.13 MB) - 压缩率 95.5%
│   └── SDN.XML (26.17 MB)
│       └── SDN_XML.ZIP (2.29 MB) - 压缩率 91.2%
│
├── 📊 CSV格式系列 (总计 7.63 MB)
│   ├── SDN.CSV (5.06 MB) - 主表
│   ├── ADD.CSV (1.54 MB) - 地址表
│   ├── ALT.CSV (1.00 MB) - 别名表
│   └── SDN_COMMENTS.CSV (27.46 KB) - 备注溢出表
│
├── 📋 固定宽度格式系列 (总计 76.88 MB)
│   ├── SDN.FF (35.13 MB) - 主文件
│   ├── ADD.FF (30.59 MB) - 地址文件
│   ├── ALT.FF (11.06 MB) - 别名文件
│   └── SDN_COMMENTS.FF (101.67 KB) - 备注溢出文件
│
├── 📄 人类可读格式
│   ├── SDNLIST.PDF - 完整列表PDF
│   └── SDNNEW25.PDF - 2025年变更记录
│
├── 🔧 技术文档
│   ├── XML.xsd (~10 KB) - 基础XML架构
│   ├── ADVANCED_XML.xsd (~50 KB) - 高级XML架构
│   ├── ENHANCED_XML.xsd (~30 KB) - 增强XML架构
│   └── DAT_SPEC.TXT (~15 KB) - CSV/FF格式规范
│
└── 🔐 校验文件
    └── MD5/SHA 数字签名 (各文件对应)
```

### 1.3 文件选择决策树

```mermaid
graph TD
    A[选择OFAC数据格式] --> B{使用场景}
    
    B -->|生产环境集成| C[SDN_ENHANCED.ZIP ⭐]
    B -->|关系图谱分析| D[SDN_ADVANCED.ZIP]
    B -->|快速原型开发| E[SDN_XML.ZIP]
    B -->|Excel数据分析| F[CSV系列]
    B -->|遗留系统集成| G[FF系列]
    B -->|人工查阅审核| H[SDNLIST.PDF]
    
    C --> I[6.06 MB下载]
    D --> J[5.13 MB下载]
    E --> K[2.29 MB下载]
    F --> L[7.63 MB下载]
    G --> M[76.88 MB下载]
    H --> N[PDF查看器]
    
    I --> O[完整数据 + 高压缩率]
    J --> P[关系数据 + 最高压缩率]
    K --> Q[基础数据 + 最小文件]
    L --> R[4个CSV文件]
    M --> S[4个FF文件]
    
    style C fill:#e1f5fe
    style I fill:#b3e5fc
```

---

## 二、XML格式详解

### 2.1 基础XML格式 (xml.xsd)

#### 2.1.1 根元素结构

```xml
<sdnList xmlns="https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML">
    <!-- 发布信息 -->
    <publshInformation>
        <Publish_Date>10/15/2025</Publish_Date>
        <Record_Count>12345</Record_Count>
    </publshInformation>
    
    <!-- SDN条目列表 -->
    <sdnEntry>...</sdnEntry>
    <sdnEntry>...</sdnEntry>
    ...
</sdnList>
```

#### 2.1.2 SDN条目完整结构

```xml
<sdnEntry>
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 基础身份信息 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <uid>12345</uid>                           <!-- 唯一标识符 (int) -->
    <firstName>John</firstName>                <!-- 名 (string, 可选) -->
    <lastName>DOE</lastName>                   <!-- 姓 (string, 必填) -->
    <title>Dr.</title>                         <!-- 头衔 (string, 可选) -->
    <sdnType>Individual</sdnType>              <!-- 类型 (string, 必填)
                                                    值: Individual/Entity/Vessel -->
    <remarks>DOB 01 Jan 1980...</remarks>      <!-- 备注 (string, 可选, 最大1000字符) -->
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 制裁项目列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <programList>
        <program>SDGT</program>                <!-- 制裁项目代码 -->
        <program>SDNTK</program>               <!-- 可以有多个 -->
    </programList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 身份证件列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <idList>
        <id>
            <uid>12345001</uid>                <!-- 证件唯一ID -->
            <idType>Passport</idType>          <!-- 证件类型 -->
            <idNumber>A1234567</idNumber>      <!-- 证件号码 -->
            <idCountry>United States</idCountry> <!-- 签发国 -->
            <issueDate>2015-01-01</issueDate>  <!-- 签发日期 -->
            <expirationDate>2025-01-01</expirationDate> <!-- 到期日期 -->
        </id>
    </idList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 别名/曾用名列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <akaList>
        <aka>
            <uid>12345101</uid>                <!-- 别名唯一ID -->
            <type>aka</type>                   <!-- 类型: aka/fka/nka -->
            <category>strong</category>        <!-- 强度: strong/weak -->
            <lastName>SMITH</lastName>         <!-- 别名姓 -->
            <firstName>Johnny</firstName>      <!-- 别名名 -->
        </aka>
    </akaList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 地址列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <addressList>
        <address>
            <uid>12345201</uid>                <!-- 地址唯一ID -->
            <address1>123 Main Street</address1>
            <address2>Suite 100</address2>
            <address3>Building A</address3>
            <city>New York</city>
            <stateOrProvince>NY</stateOrProvince>
            <postalCode>10001</postalCode>
            <country>United States</country>
            <region>North America</region>
        </address>
    </addressList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 国籍列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <nationalityList>
        <nationality>
            <uid>12345301</uid>
            <country>United States</country>
            <mainEntry>true</mainEntry>        <!-- 是否为主要国籍 -->
        </nationality>
    </nationalityList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 公民身份列表 (与国籍不同) -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <citizenshipList>
        <citizenship>
            <uid>12345401</uid>
            <country>United States</country>
            <mainEntry>true</mainEntry>
        </citizenship>
    </citizenshipList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 出生日期列表 (可能有多个) -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <dateOfBirthList>
        <dateOfBirthItem>
            <uid>12345501</uid>
            <dateOfBirth>1980-01-01</dateOfBirth>
            <mainEntry>true</mainEntry>
        </dateOfBirthItem>
    </dateOfBirthList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 出生地列表 -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <placeOfBirthList>
        <placeOfBirthItem>
            <uid>12345601</uid>
            <placeOfBirth>New York, United States</placeOfBirth>
            <mainEntry>true</mainEntry>
        </placeOfBirthItem>
    </placeOfBirthList>
    
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <!-- 船只特定信息 (仅当 sdnType="Vessel" 时) -->
    <!-- ═══════════════════════════════════════════════════════════════ -->
    <vesselInfo>
        <callSign>ABCD</callSign>              <!-- 呼号 -->
        <vesselType>Cargo</vesselType>         <!-- 船只类型 -->
        <vesselFlag>Panama</vesselFlag>        <!-- 船旗国 -->
        <vesselOwner>XYZ Shipping</vesselOwner> <!-- 船东 -->
        <tonnage>50000</tonnage>               <!-- 吨位 (int) -->
        <grossRegisteredTonnage>50000</grossRegisteredTonnage> <!-- 总登记吨位 -->
    </vesselInfo>
</sdnEntry>
```

### 2.2 高级XML格式 (advanced_xml.xsd)

#### 2.2.1 根元素结构

```xml
<Sanctions xmlns="https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML"
           Version="123" 
           DeltaBaseVersion="122">
    
    <!-- 发布日期 -->
    <DateOfIssue>
        <Year>2025</Year>
        <Month>10</Month>
        <Day>15</Day>
    </DateOfIssue>
    
    <!-- 参考值集 (枚举类型定义) -->
    <ReferenceValueSets>...</ReferenceValueSets>
    
    <!-- 位置数据 -->
    <Locations>...</Locations>
    
    <!-- 证件数据 -->
    <IDRegDocuments>...</IDRegDocuments>
    
    <!-- 不同的主体 -->
    <DistinctParties>...</DistinctParties>
    
    <!-- 主体关系 -->
    <ProfileRelationships>...</ProfileRelationships>
    
    <!-- 制裁条目 -->
    <SanctionsEntries>...</SanctionsEntries>
    
    <!-- 条目链接 -->
    <SanctionsEntryLinks>...</SanctionsEntryLinks>
</Sanctions>
```

#### 2.2.2 参考值集 (ReferenceValueSets)

这是高级XML的核心特性，定义了所有枚举类型：

```xml
<ReferenceValueSets>
    <!-- 别名类型 -->
    <AliasTypeValues>
        <AliasType ID="1">Also Known As</AliasType>
        <AliasType ID="2">Formerly Known As</AliasType>
        <AliasType ID="3">Nickname</AliasType>
    </AliasTypeValues>
    
    <!-- 国家列表 -->
    <CountryValues>
        <Country ID="1" ISO3="USA" ISO2="US" IS03166-3Code="840">
            United States
        </Country>
        <Country ID="2" ISO3="CHN" ISO2="CN" IS03166-3Code="156">
            China
        </Country>
    </CountryValues>
    
    <!-- 制裁项目 -->
    <SanctionsProgramValues>
        <SanctionsProgram ID="1" SubsidiaryBodyID="100">
            SDGT - Specially Designated Global Terrorist
        </SanctionsProgram>
        <SanctionsProgram ID="2" SubsidiaryBodyID="101">
            SDNTK - Narcotics Trafficking Kingpin
        </SanctionsProgram>
    </SanctionsProgramValues>
    
    <!-- 主体类型 -->
    <PartyTypeValues>
        <PartyType ID="1">Individual</PartyType>
        <PartyType ID="2">Entity</PartyType>
        <PartyType ID="3">Vessel</PartyType>
    </PartyTypeValues>
    
    <!-- 证件类型 -->
    <IDRegDocTypeValues>
        <IDRegDocType ID="1">Passport</IDRegDocType>
        <IDRegDocType ID="2">National ID</IDRegDocType>
        <IDRegDocType ID="3">Tax ID</IDRegDocType>
        <IDRegDocType ID="4">Business Registration</IDRegDocType>
    </IDRegDocTypeValues>
    
    <!-- 特征类型组 -->
    <FeatureTypeGroupValues>
        <FeatureTypeGroup ID="1">Biometric</FeatureTypeGroup>
        <FeatureTypeGroup ID="2">Physical Description</FeatureTypeGroup>
        <FeatureTypeGroup ID="3">Contact Information</FeatureTypeGroup>
    </FeatureTypeGroupValues>
    
    <!-- 特征类型 -->
    <FeatureTypeValues>
        <FeatureType ID="1" FeatureTypeGroupID="1">Fingerprint</FeatureType>
        <FeatureType ID="2" FeatureTypeGroupID="2">Height</FeatureType>
        <FeatureType ID="3" FeatureTypeGroupID="2">Eye Color</FeatureType>
        <FeatureType ID="4" FeatureTypeGroupID="3">Email</FeatureType>
        <FeatureType ID="5" FeatureTypeGroupID="3">Phone</FeatureType>
    </FeatureTypeValues>
    
    <!-- 关系类型 -->
    <RelationTypeValues>
        <RelationType ID="1" Symmetrical="false">Parent Of</RelationType>
        <RelationType ID="2" Symmetrical="false">Child Of</RelationType>
        <RelationType ID="3" Symmetrical="true">Spouse</RelationType>
        <RelationType ID="4" Symmetrical="false">Owner Of</RelationType>
        <RelationType ID="5" Symmetrical="false">Owned By</RelationType>
    </RelationTypeValues>
    
    <!-- 制裁措施类型 -->
    <SanctionsTypeValues>
        <SanctionsType ID="1">Asset Freeze</SanctionsType>
        <SanctionsType ID="2">Travel Ban</SanctionsType>
        <SanctionsType ID="3">Arms Embargo</SanctionsType>
    </SanctionsTypeValues>
</ReferenceValueSets>
```

#### 2.2.3 位置 (Location)

```xml
<Locations>
    <Location ID="1001">
        <Comment>Primary residence</Comment>
        
        <!-- 区域代码 -->
        <LocationAreaCode AreaCodeID="212"/>
        
        <!-- 国家 -->
        <LocationCountry CountryID="1" CountryRelevanceID="1"/>
        
        <!-- 地址部分 -->
        <LocationPart LocPartTypeID="1">  <!-- 1=Street Address -->
            <LocationPartValue Primary="true" 
                             LocPartValueTypeID="1" 
                             LocPartValueStatusID="1">
                <Comment>Verified address</Comment>
                <Value>123 Main Street, Suite 100</Value>
            </LocationPartValue>
        </LocationPart>
        
        <LocationPart LocPartTypeID="2">  <!-- 2=City -->
            <LocationPartValue Primary="true" 
                             LocPartValueTypeID="1" 
                             LocPartValueStatusID="1">
                <Value>New York</Value>
            </LocationPartValue>
        </LocationPart>
        
        <LocationPart LocPartTypeID="3">  <!-- 3=Postal Code -->
            <LocationPartValue Primary="true" 
                             LocPartValueTypeID="1" 
                             LocPartValueStatusID="1">
                <Value>10001</Value>
            </LocationPartValue>
        </LocationPart>
        
        <!-- 关联的特征版本 -->
        <FeatureVersionReference FeatureVersionID="5001"/>
        
        <!-- 关联的证件 -->
        <IDRegDocumentReference IDRegDocumentID="6001"/>
    </Location>
</Locations>
```

#### 2.2.4 证件/注册文档 (IDRegDocument)

```xml
<IDRegDocuments>
    <IDRegDocument ID="6001" 
                   IDRegDocTypeID="1"              <!-- Passport -->
                   IdentityID="7001"               <!-- 关联身份 -->
                   IssuedBy-CountryID="1"          <!-- 签发国 -->
                   IssuedIn-LocationID="1001"      <!-- 签发地 -->
                   ValidityID="1">                 <!-- 有效性 -->
        
        <Comment>Primary identification document</Comment>
        
        <!-- 证件号码 -->
        <IDRegistrationNo>A1234567</IDRegistrationNo>
        
        <!-- 签发机构 -->
        <IssuingAuthority>US Department of State</IssuingAuthority>
        
        <!-- 证件日期 -->
        <DocumentDate IDRegDocDateTypeID="1">  <!-- 1=Issue Date -->
            <DatePeriod CalendarTypeID="1"     <!-- 1=Gregorian -->
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                <Start Approximate="false" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                    <From>
                        <Year>2015</Year>
                        <Month>1</Month>
                        <Day>1</Day>
                    </From>
                </Start>
            </DatePeriod>
        </DocumentDate>
        
        <DocumentDate IDRegDocDateTypeID="2">  <!-- 2=Expiry Date -->
            <DatePeriod CalendarTypeID="1" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                <End Approximate="false" 
                     YearFixed="true" 
                     MonthFixed="true" 
                     DayFixed="true">
                    <To>
                        <Year>2025</Year>
                        <Month>1</Month>
                        <Day>1</Day>
                    </To>
                </End>
            </DatePeriod>
        </DocumentDate>
        
        <!-- 引用其他证件 -->
        <IDRegDocumentMention IDRegDocumentID="6002" 
                             ReferenceType="RefersTo"/>
        
        <!-- 关联的名称 -->
        <DocumentedNameReference DocumentedNameID="8001"/>
        
        <!-- 关联的关系 -->
        <ProfileRelationshipReference ProfileRelationshipID="9001"/>
    </IDRegDocument>
</IDRegDocuments>
```

#### 2.2.5 不同主体 (DistinctParty)

```xml
<DistinctParties>
    <DistinctParty FixedRef="DP-12345">
        <Comment>High-risk individual</Comment>
        
        <!-- 档案 (Profile) -->
        <Profile ID="10001" PartySubTypeID="1">  <!-- 1=Natural Person -->
            <Comment>Primary profile</Comment>
            
            <!-- 身份 (Identity) -->
            <Identity ID="7001" 
                     FixedRef="ID-7001" 
                     Primary="true" 
                     False="false">
                <Comment>Legal name</Comment>
                
                <!-- 别名 (Alias) -->
                <Alias FixedRef="AL-7001-001" 
                      AliasTypeID="1"           <!-- 1=AKA -->
                      Primary="true" 
                      LowQuality="false">
                    <Comment>Primary alias</Comment>
                    
                    <!-- 有效期 -->
                    <DatePeriod CalendarTypeID="1" 
                               YearFixed="true" 
                               MonthFixed="true" 
                               DayFixed="false">
                        <Start Approximate="true" 
                               YearFixed="true" 
                               MonthFixed="false" 
                               DayFixed="false">
                            <From>
                                <Year>1980</Year>
                                <Month>1</Month>
                                <Day>1</Day>
                            </From>
                        </Start>
                    </DatePeriod>
                    
                    <!-- 文档化的名称 -->
                    <DocumentedName ID="8001" 
                                   FixedRef="DN-8001" 
                                   DocNameStatusID="1">
                        <Comment>Official name</Comment>
                        
                        <!-- 名称部分 -->
                        <DocumentedNamePart LeadingChars="" TrailingChars="">
                            <NamePartValue NamePartGroupID="1"      <!-- 1=Given Name -->
                                         ScriptID="1"              <!-- 1=Latin -->
                                         ScriptStatusID="1"        <!-- 1=Primary -->
                                         Acronym="false">
                                John
                            </NamePartValue>
                        </DocumentedNamePart>
                        
                        <DocumentedNamePart LeadingChars="" TrailingChars="">
                            <NamePartValue NamePartGroupID="2"      <!-- 2=Family Name -->
                                         ScriptID="1" 
                                         ScriptStatusID="1" 
                                         Acronym="false">
                                DOE
                            </NamePartValue>
                        </DocumentedNamePart>
                        
                        <!-- 名称对应的国家 -->
                        <DocumentedNameCountry CountryID="1">
                            <Comment>US spelling</Comment>
                        </DocumentedNameCountry>
                        
                        <!-- 关联证件 -->
                        <IDRegDocumentReference IDRegDocumentID="6001"/>
                    </DocumentedName>
                </Alias>
                
                <!-- 名称部分组 -->
                <NamePartGroups>
                    <MasterNamePartGroup>
                        <NamePartGroup ID="1" NamePartTypeID="1"/>  <!-- Given Name -->
                        <NamePartGroup ID="2" NamePartTypeID="2"/>  <!-- Family Name -->
                    </MasterNamePartGroup>
                </NamePartGroups>
                
                <!-- 关联证件 -->
                <IDRegDocumentReference IDRegDocumentID="6001"/>
            </Identity>
            
            <!-- 特征 (Feature) -->
            <Feature ID="11001" FeatureTypeID="2">  <!-- 2=Height -->
                <!-- 特征版本 -->
                <FeatureVersion ID="5001" ReliabilityID="1">  <!-- 1=Confirmed -->
                    <Comment>As per passport</Comment>
                    
                    <!-- 时间段 -->
                    <DatePeriod CalendarTypeID="1" 
                               YearFixed="true" 
                               MonthFixed="true" 
                               DayFixed="true">
                        <Start Approximate="false" 
                               YearFixed="true" 
                               MonthFixed="true" 
                               DayFixed="true">
                            <From>
                                <Year>2015</Year>
                                <Month>1</Month>
                                <Day>1</Day>
                            </From>
                        </Start>
                    </DatePeriod>
                    
                    <!-- 特征详情 -->
                    <VersionDetail DetailTypeID="1"           <!-- 1=Height in cm -->
                                  DetailReferenceID="101">   <!-- 175 cm -->
                        175
                    </VersionDetail>
                    
                    <!-- 位置 -->
                    <VersionLocation LocationID="1001"/>
                    
                    <!-- 关联证件 -->
                    <IDRegDocumentReference IDRegDocumentID="6001"/>
                </FeatureVersion>
                
                <!-- 身份引用 -->
                <IdentityReference IdentityID="7001" 
                                  IdentityFeatureLinkTypeID="1"/>
            </Feature>
            
            <!-- 制裁条目引用 -->
            <SanctionsEntryReference SanctionsEntryID="12001"/>
            
            <!-- 外部引用 -->
            <ExternalReference ExRefTypeID="1">  <!-- 1=INTERPOL -->
                <Comment>Red Notice</Comment>
                <ExRefValue>2024/12345</ExRefValue>
                <DirectURL>https://www.interpol.int/...</DirectURL>
                
                <SubLink TargetTypeID="1">  <!-- 1=Document -->
                    <Description>Red Notice PDF</Description>
                    <DirectURL>https://www.interpol.int/.../notice.pdf</DirectURL>
                </SubLink>
            </ExternalReference>
        </Profile>
    </DistinctParty>
</DistinctParties>
```

#### 2.2.6 主体关系 (ProfileRelationship)

```xml
<ProfileRelationships>
    <ProfileRelationship ID="9001" 
                        From-ProfileID="10001"           <!-- John DOE -->
                        To-ProfileID="10002"             <!-- Jane DOE -->
                        RelationTypeID="3"               <!-- Spouse -->
                        RelationQualityID="1"            <!-- Confirmed -->
                        Former="false" 
                        SanctionsEntryID="12001">
        <Comment>Married since 2010</Comment>
        
        <!-- 关系有效期 -->
        <DatePeriod CalendarTypeID="1" 
                   YearFixed="true" 
                   MonthFixed="true" 
                   DayFixed="true">
            <Start Approximate="false" 
                   YearFixed="true" 
                   MonthFixed="true" 
                   DayFixed="true">
                <From>
                    <Year>2010</Year>
                    <Month>6</Month>
                    <Day>15</Day>
                </From>
            </Start>
        </DatePeriod>
        
        <!-- 关联证件 -->
        <IDRegDocumentReference IDRegDocumentID="6003"/>
    </ProfileRelationship>
</ProfileRelationships>
```

#### 2.2.7 制裁条目 (SanctionsEntry)

```xml
<SanctionsEntries>
    <SanctionsEntry ID="12001" 
                   ProfileID="10001" 
                   ListID="1"                    <!-- 1=SDN -->
                   EntryProfileRef="SDN-12345" 
                   EntryDeltaFlag="NewEntry">
        <Comment>Added to SDN list</Comment>
        
        <!-- 制裁限制 -->
        <LimitationsToListing>
            Subject to general license 123 for humanitarian transactions
        </LimitationsToListing>
        
        <!-- 条目事件 -->
        <EntryEvent ID="13001" 
                   EntryEventTypeID="1"          <!-- 1=Listed -->
                   LegalBasisID="201">          <!-- Executive Order 13224 -->
            <Comment>Initial listing</Comment>
            <Date CalendarTypeID="1">
                <Year>2020</Year>
                <Month>5</Month>
                <Day>15</Day>
            </Date>
        </EntryEvent>
        
        <!-- 制裁措施 -->
        <SanctionsMeasure ID="14001" 
                         SanctionsTypeID="1">    <!-- 1=Asset Freeze -->
            <Comment>All US assets frozen</Comment>
            <DatePeriod CalendarTypeID="1" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                <Start Approximate="false" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                    <From>
                        <Year>2020</Year>
                        <Month>5</Month>
                        <Day>15</Day>
                    </From>
                </Start>
            </DatePeriod>
        </SanctionsMeasure>
        
        <SanctionsMeasure ID="14002" 
                         SanctionsTypeID="2">    <!-- 2=Travel Ban -->
            <Comment>Travel ban to US</Comment>
            <DatePeriod CalendarTypeID="1" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                <Start Approximate="false" 
                       YearFixed="true" 
                       MonthFixed="true" 
                       DayFixed="true">
                    <From>
                        <Year>2020</Year>
                        <Month>5</Month>
                        <Day>15</Day>
                    </From>
                </Start>
            </DatePeriod>
        </SanctionsMeasure>
        
        <!-- 支持信息 -->
        <SupportingInfo ID="15001" 
                       SupInfoTypeID="1">        <!-- 1=Statement of Reasons -->
            <Text>
                Listed for providing material support to terrorist organizations
            </Text>
            <DirectURL>https://home.treasury.gov/...</DirectURL>
        </SupportingInfo>
        
        <!-- 关联关系 -->
        <ProfileRelationshipReference ProfileRelationshipID="9001"/>
    </SanctionsEntry>
</SanctionsEntries>
```

#### 2.2.8 条目链接 (SanctionsEntryLink)

```xml
<SanctionsEntryLinks>
    <SanctionsEntryLink ID="16001" 
                       EntryA-SanctionsEntryID="12001"  <!-- John DOE -->
                       EntryB-SanctionsEntryID="12002"  <!-- ABC Corp -->
                       EntryLinkTypeID="1">             <!-- 1=Ownership -->
        <Comment>John DOE owns ABC Corp</Comment>
        <Date CalendarTypeID="1">
            <Year>2020</Year>
            <Month>1</Month>
            <Day>1</Day>
        </Date>
    </SanctionsEntryLink>
</SanctionsEntryLinks>
```

---

## 三、CSV/FF格式详解

### 3.1 主文件 (SDN.CSV / SDN.FF)

#### 3.1.1 字段结构

| 列序号 | 字段名 | 类型 | 大小 | CSV位置 | FF位置 | 说明 |
|-------|--------|------|------|---------|--------|------|
| 1 | `ent_num` | number | 10 | 1 | 1-10 | **唯一记录标识符** |
| 2 | `SDN_Name` | text | 350 | 2 | 11-360 | SDN名称 |
| 3 | `SDN_Type` | text | 12 | 3 | 361-372 | SDN类型 (Individual/Entity/Vessel) |
| 4 | `Program` | text | 200 | 4 | 373-572 | 制裁项目名称 |
| 5 | `Title` | text | 200 | 5 | 573-772 | 个人头衔 |
| 6 | `Call_Sign` | text | 8 | 6 | 773-780 | 船只呼号 |
| 7 | `Vess_type` | text | 25 | 7 | 781-805 | 船只类型 |
| 8 | `Tonnage` | text | 14 | 8 | 806-819 | 船只吨位 |
| 9 | `GRT` | text | 8 | 9 | 820-827 | 总登记吨位 |
| 10 | `Vess_flag` | text | 40 | 10 | 828-867 | 船旗国 |
| 11 | `Vess_owner` | text | 150 | 11 | 868-1017 | 船东 |
| 12 | `Remarks` | text | 1000 | 12 | 1018-2017 | **备注** (包含DOB/POB/别名等) |

#### 3.1.2 示例数据

```csv
ent_num,SDN_Name,SDN_Type,Program,Title,Call_Sign,Vess_type,Tonnage,GRT,Vess_flag,Vess_owner,Remarks
12345,"DOE, John",individual,SDGT,-0-,-0-,-0-,-0-,-0-,-0-,-0-,"DOB 01 Jan 1980; POB New York, US; Passport A1234567 (US); a.k.a. 'Johnny DOE'; a.k.a. 'SMITH, John'."
```

#### 3.1.3 备注字段解析

备注字段 (`Remarks`) 包含多种信息，格式如下：

```
DOB <date>; POB <place>; Passport <number> (<country>); a.k.a. '<alias>'; nationality <country>; ...
```

**常见缩写**:
- `DOB` = Date of Birth (出生日期)
- `POB` = Place of Birth (出生地)
- `a.k.a.` = also known as (别名，强别名)
- `'quoted a.k.a.'` = 弱别名 (用引号括起)
- `fka` = formerly known as (曾用名)
- `nka` = now known as (现用名)

**弱别名标识**:
- 弱别名在备注中用**单引号**括起: `'ABU AL-FOUTOUH'`
- 强别名不用引号: `JOHNNY DOE`

### 3.2 地址文件 (ADD.CSV / ADD.FF)

#### 3.2.1 字段结构

| 列序号 | 字段名 | 类型 | 大小 | CSV位置 | FF位置 | 说明 |
|-------|--------|------|------|---------|--------|------|
| 1 | `Ent_num` | number | 10 | 1 | 1-10 | **关联主记录** (外键) |
| 2 | `Add_num` | number | 10 | 2 | 11-20 | 地址唯一标识符 |
| 3 | `Address` | text | 750 | 3 | 21-770 | 街道地址 |
| 4 | `City/State/Province/Postal Code` | text | 116 | 4 | 771-886 | 城市/州/邮编 |
| 5 | `Country` | text | 250 | 5 | 887-1136 | 国家 |
| 6 | `Add_remarks` | text | 200 | 6 | 1137-1336 | 地址备注 |

#### 3.2.2 示例数据

```csv
Ent_num,Add_num,Address,City/State/Province/Postal Code,Country,Add_remarks
12345,1,"123 Main Street, Suite 100","New York, NY 10001",United States,"Primary residence"
12345,2,"456 Oak Avenue","Los Angeles, CA 90001",United States,"Secondary address"
```

### 3.3 别名文件 (ALT.CSV / ALT.FF)

#### 3.3.1 字段结构

| 列序号 | 字段名 | 类型 | 大小 | CSV位置 | FF位置 | 说明 |
|-------|--------|------|------|---------|--------|------|
| 1 | `ent_num` | number | 10 | 1 | 1-10 | **关联主记录** (外键) |
| 2 | `alt_num` | number | 10 | 2 | 11-20 | 别名唯一标识符 |
| 3 | `alt_type` | text | 8 | 3 | 21-28 | 别名类型 (aka/fka/nka) |
| 4 | `alt_name` | text | 350 | 4 | 29-378 | 别名 |
| 5 | `alt_remarks` | text | 200 | 5 | 379-578 | 别名备注 |

#### 3.3.2 别名类型说明

| 类型 | 全称 | 中文 | 说明 |
|-----|------|------|------|
| `aka` | Also Known As | 别名 | 也称为、化名 |
| `fka` | Formerly Known As | 曾用名 | 以前称为 |
| `nka` | Now Known As | 现用名 | 现在称为 |

#### 3.3.3 示例数据

```csv
ent_num,alt_num,alt_type,alt_name,alt_remarks
12345,1,aka,"DOE, Johnny",-0-
12345,2,fka,"SMITH, John","Former name before 2010"
```

### 3.4 溢出备注文件 (SDN_COMMENTS.CSV / .FF)

当备注字段超过1000字符时，额外的内容会存储在此文件中。

#### 3.4.1 字段结构

与主文件 (SDN) 相同，但 `Remarks` 字段**无长度限制**。

#### 3.4.2 使用场景

```
主文件 SDN.CSV:
- Remarks 字段限制在 1000 字符
- 超出部分被截断

溢出文件 SDN_COMMENTS.CSV:
- 包含完整的 Remarks 内容
- 无长度限制
- 需要与主文件合并使用
```

---

## 四、字段映射关系

### 4.1 XML ↔ CSV 字段映射

| 基础XML (xml.xsd) | CSV字段 | Advanced XML | 说明 |
|-------------------|---------|--------------|------|
| `<uid>` | `ent_num` | `Profile@ID` | 唯一标识符 |
| `<firstName>` | - | `NamePartValue` (type=Given) | 名 |
| `<lastName>` | `SDN_Name` (姓,名) | `NamePartValue` (type=Family) | 姓 |
| `<title>` | `Title` | - | 头衔 |
| `<sdnType>` | `SDN_Type` | `PartySubType` | 主体类型 |
| `<programList><program>` | `Program` | `SanctionsProgram` | 制裁项目 |
| `<remarks>` | `Remarks` | `Comment` | 备注 |
| `<idList><id>` | Remarks中 | `IDRegDocument` | 证件 |
| `<akaList><aka>` | ALT.CSV | `Alias` + `DocumentedName` | 别名 |
| `<addressList><address>` | ADD.CSV | `Location` | 地址 |
| `<nationalityList>` | Remarks中 | `Feature` (nationality) | 国籍 |
| `<dateOfBirthList>` | Remarks中 "DOB" | `DatePeriod` | 出生日期 |
| `<placeOfBirthList>` | Remarks中 "POB" | `Feature` (place of birth) | 出生地 |
| `<vesselInfo>` | `Call_Sign`, `Vess_type`, 等 | `Feature` (vessel) | 船只信息 |

### 4.2 数据关联关系

```
SDN 主文件 (ent_num)
  ├── 1:N → ADD 地址文件 (ent_num FK)
  ├── 1:N → ALT 别名文件 (ent_num FK)
  └── 1:1 → SDN_COMMENTS 溢出文件 (ent_num FK)

Advanced XML 关联:
DistinctParty
  └── 1:N → Profile
        ├── 1:N → Identity
        │     ├── 1:N → Alias
        │     │     └── 1:N → DocumentedName
        │     └── 0:N → IDRegDocument
        ├── 1:N → Feature
        │     └── 1:N → FeatureVersion
        └── 1:N → SanctionsEntry
              ├── 1:N → EntryEvent
              ├── 1:N → SanctionsMeasure
              └── 0:N → SupportingInfo

ProfileRelationship (关联两个 Profile)
SanctionsEntryLink (关联两个 SanctionsEntry)
```

### 4.3 制裁项目代码映射

| 代码 | 完整名称 | CSV Program字段 | Advanced XML SanctionsProgram |
|-----|----------|----------------|------------------------------|
| SDGT | Specially Designated Global Terrorist | "SDGT" | SanctionsProgramID=X |
| SDNTK | Specially Designated Narcotics Trafficking Kingpin | "SDNTK" | SanctionsProgramID=Y |
| IRAN | Iran Sanctions | "IRAN" | SanctionsProgramID=Z |
| ... | ... | ... | ... |

---

## 五、数据解析实现

### 5.1 基础XML解析器

```python
# ofac_xml_parser.py

from lxml import etree
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class SDNEntry:
    """SDN条目数据类"""
    uid: int
    first_name: Optional[str]
    last_name: str
    title: Optional[str]
    sdn_type: str
    remarks: Optional[str]
    programs: List[str]
    ids: List[Dict]
    aliases: List[Dict]
    addresses: List[Dict]
    nationalities: List[str]
    citizenships: List[str]
    dates_of_birth: List[str]
    places_of_birth: List[str]
    vessel_info: Optional[Dict]

class OFACXMLParser:
    """OFAC XML 解析器"""
    
    def __init__(self, xml_path: str):
        self.xml_path = xml_path
        self.tree = etree.parse(xml_path)
        self.root = self.tree.getroot()
        
        # 命名空间
        self.ns = {
            'ofac': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML'
        }
    
    def get_publish_info(self) -> Dict:
        """获取发布信息"""
        pub_info = self.root.find('ofac:publshInformation', self.ns)
        
        return {
            'publish_date': self._get_text(pub_info, 'ofac:Publish_Date'),
            'record_count': int(self._get_text(pub_info, 'ofac:Record_Count') or 0)
        }
    
    def parse_all_entries(self) -> List[SDNEntry]:
        """解析所有SDN条目"""
        entries = []
        
        for sdn_entry in self.root.findall('ofac:sdnEntry', self.ns):
            entry = self.parse_entry(sdn_entry)
            entries.append(entry)
        
        return entries
    
    def parse_entry(self, sdn_entry) -> SDNEntry:
        """解析单个SDN条目"""
        
        # 基础字段
        uid = int(self._get_text(sdn_entry, 'ofac:uid'))
        first_name = self._get_text(sdn_entry, 'ofac:firstName')
        last_name = self._get_text(sdn_entry, 'ofac:lastName')
        title = self._get_text(sdn_entry, 'ofac:title')
        sdn_type = self._get_text(sdn_entry, 'ofac:sdnType')
        remarks = self._get_text(sdn_entry, 'ofac:remarks')
        
        # 制裁项目
        programs = []
        program_list = sdn_entry.find('ofac:programList', self.ns)
        if program_list is not None:
            programs = [
                p.text for p in program_list.findall('ofac:program', self.ns)
                if p.text
            ]
        
        # 证件
        ids = self._parse_ids(sdn_entry)
        
        # 别名
        aliases = self._parse_aliases(sdn_entry)
        
        # 地址
        addresses = self._parse_addresses(sdn_entry)
        
        # 国籍
        nationalities = self._parse_nationalities(sdn_entry)
        
        # 公民身份
        citizenships = self._parse_citizenships(sdn_entry)
        
        # 出生日期
        dates_of_birth = self._parse_dates_of_birth(sdn_entry)
        
        # 出生地
        places_of_birth = self._parse_places_of_birth(sdn_entry)
        
        # 船只信息
        vessel_info = self._parse_vessel_info(sdn_entry)
        
        return SDNEntry(
            uid=uid,
            first_name=first_name,
            last_name=last_name,
            title=title,
            sdn_type=sdn_type,
            remarks=remarks,
            programs=programs,
            ids=ids,
            aliases=aliases,
            addresses=addresses,
            nationalities=nationalities,
            citizenships=citizenships,
            dates_of_birth=dates_of_birth,
            places_of_birth=places_of_birth,
            vessel_info=vessel_info
        )
    
    def _parse_ids(self, sdn_entry) -> List[Dict]:
        """解析证件列表"""
        ids = []
        id_list = sdn_entry.find('ofac:idList', self.ns)
        
        if id_list is not None:
            for id_elem in id_list.findall('ofac:id', self.ns):
                ids.append({
                    'uid': int(self._get_text(id_elem, 'ofac:uid') or 0),
                    'id_type': self._get_text(id_elem, 'ofac:idType'),
                    'id_number': self._get_text(id_elem, 'ofac:idNumber'),
                    'id_country': self._get_text(id_elem, 'ofac:idCountry'),
                    'issue_date': self._get_text(id_elem, 'ofac:issueDate'),
                    'expiration_date': self._get_text(id_elem, 'ofac:expirationDate')
                })
        
        return ids
    
    def _parse_aliases(self, sdn_entry) -> List[Dict]:
        """解析别名列表"""
        aliases = []
        aka_list = sdn_entry.find('ofac:akaList', self.ns)
        
        if aka_list is not None:
            for aka in aka_list.findall('ofac:aka', self.ns):
                aliases.append({
                    'uid': int(self._get_text(aka, 'ofac:uid') or 0),
                    'type': self._get_text(aka, 'ofac:type'),
                    'category': self._get_text(aka, 'ofac:category'),
                    'first_name': self._get_text(aka, 'ofac:firstName'),
                    'last_name': self._get_text(aka, 'ofac:lastName')
                })
        
        return aliases
    
    def _parse_addresses(self, sdn_entry) -> List[Dict]:
        """解析地址列表"""
        addresses = []
        address_list = sdn_entry.find('ofac:addressList', self.ns)
        
        if address_list is not None:
            for addr in address_list.findall('ofac:address', self.ns):
                addresses.append({
                    'uid': int(self._get_text(addr, 'ofac:uid') or 0),
                    'address1': self._get_text(addr, 'ofac:address1'),
                    'address2': self._get_text(addr, 'ofac:address2'),
                    'address3': self._get_text(addr, 'ofac:address3'),
                    'city': self._get_text(addr, 'ofac:city'),
                    'state_or_province': self._get_text(addr, 'ofac:stateOrProvince'),
                    'postal_code': self._get_text(addr, 'ofac:postalCode'),
                    'country': self._get_text(addr, 'ofac:country'),
                    'region': self._get_text(addr, 'ofac:region')
                })
        
        return addresses
    
    def _parse_nationalities(self, sdn_entry) -> List[str]:
        """解析国籍列表"""
        nationalities = []
        nationality_list = sdn_entry.find('ofac:nationalityList', self.ns)
        
        if nationality_list is not None:
            for nat in nationality_list.findall('ofac:nationality', self.ns):
                country = self._get_text(nat, 'ofac:country')
                if country:
                    nationalities.append(country)
        
        return nationalities
    
    def _parse_citizenships(self, sdn_entry) -> List[str]:
        """解析公民身份列表"""
        citizenships = []
        citizenship_list = sdn_entry.find('ofac:citizenshipList', self.ns)
        
        if citizenship_list is not None:
            for cit in citizenship_list.findall('ofac:citizenship', self.ns):
                country = self._get_text(cit, 'ofac:country')
                if country:
                    citizenships.append(country)
        
        return citizenships
    
    def _parse_dates_of_birth(self, sdn_entry) -> List[str]:
        """解析出生日期列表"""
        dates = []
        dob_list = sdn_entry.find('ofac:dateOfBirthList', self.ns)
        
        if dob_list is not None:
            for dob_item in dob_list.findall('ofac:dateOfBirthItem', self.ns):
                dob = self._get_text(dob_item, 'ofac:dateOfBirth')
                if dob:
                    dates.append(dob)
        
        return dates
    
    def _parse_places_of_birth(self, sdn_entry) -> List[str]:
        """解析出生地列表"""
        places = []
        pob_list = sdn_entry.find('ofac:placeOfBirthList', self.ns)
        
        if pob_list is not None:
            for pob_item in pob_list.findall('ofac:placeOfBirthItem', self.ns):
                pob = self._get_text(pob_item, 'ofac:placeOfBirth')
                if pob:
                    places.append(pob)
        
        return places
    
    def _parse_vessel_info(self, sdn_entry) -> Optional[Dict]:
        """解析船只信息"""
        vessel_info = sdn_entry.find('ofac:vesselInfo', self.ns)
        
        if vessel_info is not None:
            return {
                'call_sign': self._get_text(vessel_info, 'ofac:callSign'),
                'vessel_type': self._get_text(vessel_info, 'ofac:vesselType'),
                'vessel_flag': self._get_text(vessel_info, 'ofac:vesselFlag'),
                'vessel_owner': self._get_text(vessel_info, 'ofac:vesselOwner'),
                'tonnage': self._get_int(vessel_info, 'ofac:tonnage'),
                'gross_registered_tonnage': self._get_int(vessel_info, 'ofac:grossRegisteredTonnage')
            }
        
        return None
    
    def _get_text(self, element, path: str) -> Optional[str]:
        """安全获取元素文本"""
        if element is None:
            return None
        
        child = element.find(path, self.ns)
        if child is not None and child.text:
            text = child.text.strip()
            # 处理 OFAC 的 null 值
            if text == '-0-':
                return None
            return text
        return None
    
    def _get_int(self, element, path: str) -> Optional[int]:
        """安全获取整数值"""
        text = self._get_text(element, path)
        if text:
            try:
                return int(text)
            except ValueError:
                return None
        return None

# 使用示例
if __name__ == '__main__':
    parser = OFACXMLParser('data/sdn.xml')
    
    # 获取发布信息
    pub_info = parser.get_publish_info()
    print(f"发布日期: {pub_info['publish_date']}")
    print(f"记录数: {pub_info['record_count']}")
    
    # 解析所有条目
    entries = parser.parse_all_entries()
    print(f"成功解析 {len(entries)} 条SDN记录")
    
    # 显示第一条记录
    if entries:
        first = entries[0]
        print(f"\n第一条记录:")
        print(f"  UID: {first.uid}")
        print(f"  姓名: {first.first_name} {first.last_name}")
        print(f"  类型: {first.sdn_type}")
        print(f"  项目: {', '.join(first.programs)}")
        print(f"  别名数: {len(first.aliases)}")
        print(f"  地址数: {len(first.addresses)}")
```

### 5.2 CSV解析器

```python
# ofac_csv_parser.py

import csv
from typing import Dict, List, Iterator
from pathlib import Path
import re

class OFACCSVParser:
    """OFAC CSV 解析器"""
    
    def __init__(self, base_path: str):
        """
        Args:
            base_path: CSV文件所在目录
        """
        self.base_path = Path(base_path)
        self.sdn_file = self.base_path / 'sdn.csv'
        self.add_file = self.base_path / 'add.csv'
        self.alt_file = self.base_path / 'alt.csv'
        self.comments_file = self.base_path / 'sdn_comments.csv'
    
    def parse_sdn(self) -> List[Dict]:
        """解析SDN主文件"""
        entries = []
        
        with open(self.sdn_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 处理 null 值
                entry = {
                    k: (None if v == '-0-' else v)
                    for k, v in row.items()
                }
                
                # 解析备注字段
                if entry.get('Remarks'):
                    parsed_remarks = self._parse_remarks(entry['Remarks'])
                    entry['parsed_remarks'] = parsed_remarks
                
                entries.append(entry)
        
        return entries
    
    def parse_addresses(self) -> Dict[str, List[Dict]]:
        """解析地址文件，按 ent_num 分组"""
        addresses = {}
        
        if not self.add_file.exists():
            return addresses
        
        with open(self.add_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row['Ent_num']
                
                addr = {
                    'add_num': row['Add_num'],
                    'address': row['Address'] if row['Address'] != '-0-' else None,
                    'city_state_postal': row.get('City/State/Province/Postal Code'),
                    'country': row['Country'] if row['Country'] != '-0-' else None,
                    'remarks': row['Add_remarks'] if row['Add_remarks'] != '-0-' else None
                }
                
                if ent_num not in addresses:
                    addresses[ent_num] = []
                addresses[ent_num].append(addr)
        
        return addresses
    
    def parse_aliases(self) -> Dict[str, List[Dict]]:
        """解析别名文件，按 ent_num 分组"""
        aliases = {}
        
        if not self.alt_file.exists():
            return aliases
        
        with open(self.alt_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row['ent_num']
                
                alias = {
                    'alt_num': row['alt_num'],
                    'alt_type': row['alt_type'],
                    'alt_name': row['alt_name'],
                    'remarks': row['alt_remarks'] if row['alt_remarks'] != '-0-' else None
                }
                
                if ent_num not in aliases:
                    aliases[ent_num] = []
                aliases[ent_num].append(alias)
        
        return aliases
    
    def parse_comments(self) -> Dict[str, str]:
        """解析溢出备注文件"""
        comments = {}
        
        if not self.comments_file.exists():
            return comments
        
        with open(self.comments_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ent_num = row['ent_num']
                remarks = row['Remarks']
                if remarks and remarks != '-0-':
                    comments[ent_num] = remarks
        
        return comments
    
    def _parse_remarks(self, remarks: str) -> Dict:
        """解析备注字段，提取结构化信息"""
        parsed = {
            'dobs': [],
            'pobs': [],
            'passports': [],
            'nationalities': [],
            'strong_aliases': [],
            'weak_aliases': [],
            'other_info': []
        }
        
        # 分割备注内容
        parts = remarks.split(';')
        
        for part in parts:
            part = part.strip()
            
            # DOB (Date of Birth)
            dob_match = re.match(r'DOB\s+(.+)', part, re.IGNORECASE)
            if dob_match:
                parsed['dobs'].append(dob_match.group(1))
                continue
            
            # POB (Place of Birth)
            pob_match = re.match(r'POB\s+(.+)', part, re.IGNORECASE)
            if pob_match:
                parsed['pobs'].append(pob_match.group(1))
                continue
            
            # Passport
            passport_match = re.match(r'Passport\s+(.+?)\s*\((.+?)\)', part, re.IGNORECASE)
            if passport_match:
                parsed['passports'].append({
                    'number': passport_match.group(1),
                    'country': passport_match.group(2)
                })
                continue
            
            # Nationality
            nat_match = re.match(r'nationality\s+(.+)', part, re.IGNORECASE)
            if nat_match:
                parsed['nationalities'].append(nat_match.group(1))
                continue
            
            # AKA (别名)
            aka_match = re.match(r"a\.k\.a\.\s+['\"](.+?)['\"]", part, re.IGNORECASE)
            if aka_match:
                # 弱别名（带引号）
                parsed['weak_aliases'].append(aka_match.group(1))
                continue
            
            aka_match = re.match(r'a\.k\.a\.\s+(.+)', part, re.IGNORECASE)
            if aka_match:
                # 强别名（无引号）
                parsed['strong_aliases'].append(aka_match.group(1))
                continue
            
            # FKA / NKA
            fka_match = re.match(r'(fka|nka)\s+(.+)', part, re.IGNORECASE)
            if fka_match:
                alias_type = fka_match.group(1).upper()
                alias_name = fka_match.group(2)
                parsed['strong_aliases'].append(f"{alias_type}: {alias_name}")
                continue
            
            # 其他信息
            if part:
                parsed['other_info'].append(part)
        
        return parsed
    
    def merge_all_data(self) -> List[Dict]:
        """合并所有数据源"""
        # 解析各文件
        sdn_entries = self.parse_sdn()
        addresses = self.parse_addresses()
        aliases = self.parse_aliases()
        comments = self.parse_comments()
        
        # 合并数据
        for entry in sdn_entries:
            ent_num = entry['ent_num']
            
            # 添加地址
            if ent_num in addresses:
                entry['addresses'] = addresses[ent_num]
            else:
                entry['addresses'] = []
            
            # 添加别名
            if ent_num in aliases:
                entry['aliases'] = aliases[ent_num]
            else:
                entry['aliases'] = []
            
            # 添加完整备注（如果有溢出）
            if ent_num in comments:
                entry['full_remarks'] = comments[ent_num]
                entry['parsed_remarks'] = self._parse_remarks(comments[ent_num])
        
        return sdn_entries

# 使用示例
if __name__ == '__main__':
    parser = OFACCSVParser('data/ofac_csv')
    
    # 合并所有数据
    entries = parser.merge_all_data()
    
    print(f"成功解析 {len(entries)} 条SDN记录")
    
    # 显示第一条记录
    if entries:
        first = entries[0]
        print(f"\n第一条记录:")
        print(f"  编号: {first['ent_num']}")
        print(f"  姓名: {first['SDN_Name']}")
        print(f"  类型: {first['SDN_Type']}")
        print(f"  项目: {first['Program']}")
        print(f"  地址数: {len(first['addresses'])}")
        print(f"  别名数: {len(first['aliases'])}")
        
        if first.get('parsed_remarks'):
            pr = first['parsed_remarks']
            print(f"  出生日期: {pr['dobs']}")
            print(f"  出生地: {pr['pobs']}")
            print(f"  护照: {pr['passports']}")
            print(f"  强别名: {pr['strong_aliases']}")
            print(f"  弱别名: {pr['weak_aliases']}")
```

### 5.3 高级XML解析器

```python
# ofac_advanced_xml_parser.py

from lxml import etree
from typing import Dict, List, Optional
from dataclasses import dataclass, field

@dataclass
class ReferenceValues:
    """参考值集"""
    alias_types: Dict[int, str] = field(default_factory=dict)
    countries: Dict[int, Dict] = field(default_factory=dict)
    sanctions_programs: Dict[int, str] = field(default_factory=dict)
    party_types: Dict[int, str] = field(default_factory=dict)
    id_types: Dict[int, str] = field(default_factory=dict)
    feature_types: Dict[int, str] = field(default_factory=dict)
    relation_types: Dict[int, Dict] = field(default_factory=dict)

class OFACAdvancedXMLParser:
    """OFAC Advanced XML 解析器"""
    
    def __init__(self, xml_path: str):
        self.xml_path = xml_path
        self.tree = etree.parse(xml_path)
        self.root = self.tree.getroot()
        
        # 命名空间
        self.ns = {
            'un': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML'
        }
        
        # 解析参考值
        self.ref_values = self._parse_reference_values()
    
    def _parse_reference_values(self) -> ReferenceValues:
        """解析参考值集"""
        ref = ReferenceValues()
        
        rv_sets = self.root.find('un:ReferenceValueSets', self.ns)
        if rv_sets is None:
            return ref
        
        # 别名类型
        for at in rv_sets.findall('.//un:AliasType', self.ns):
            ref.alias_types[int(at.get('ID'))] = at.text
        
        # 国家
        for country in rv_sets.findall('.//un:Country', self.ns):
            ref.countries[int(country.get('ID'))] = {
                'name': country.text,
                'iso2': country.get('ISO2'),
                'iso3': country.get('ISO3'),
                'iso3166': country.get('IS03166-3Code')
            }
        
        # 制裁项目
        for sp in rv_sets.findall('.//un:SanctionsProgram', self.ns):
            ref.sanctions_programs[int(sp.get('ID'))] = sp.text
        
        # 主体类型
        for pt in rv_sets.findall('.//un:PartyType', self.ns):
            ref.party_types[int(pt.get('ID'))] = pt.text
        
        # 证件类型
        for idt in rv_sets.findall('.//un:IDRegDocType', self.ns):
            ref.id_types[int(idt.get('ID'))] = idt.text
        
        # 特征类型
        for ft in rv_sets.findall('.//un:FeatureType', self.ns):
            ref.feature_types[int(ft.get('ID'))] = ft.text
        
        # 关系类型
        for rt in rv_sets.findall('.//un:RelationType', self.ns):
            ref.relation_types[int(rt.get('ID'))] = {
                'name': rt.text,
                'symmetrical': rt.get('Symmetrical') == 'true'
            }
        
        return ref
    
    def parse_distinct_parties(self) -> List[Dict]:
        """解析不同主体"""
        parties = []
        
        dp_list = self.root.find('un:DistinctParties', self.ns)
        if dp_list is None:
            return parties
        
        for dp in dp_list.findall('un:DistinctParty', self.ns):
            party = {
                'fixed_ref': dp.get('FixedRef'),
                'profiles': []
            }
            
            # 解析档案
            for profile in dp.findall('un:Profile', self.ns):
                party['profiles'].append(self._parse_profile(profile))
            
            parties.append(party)
        
        return parties
    
    def _parse_profile(self, profile) -> Dict:
        """解析档案"""
        profile_data = {
            'id': int(profile.get('ID')),
            'party_sub_type_id': int(profile.get('PartySubTypeID')),
            'identities': [],
            'features': [],
            'sanctions_entries': []
        }
        
        # 身份
        for identity in profile.findall('un:Identity', self.ns):
            profile_data['identities'].append(self._parse_identity(identity))
        
        # 特征
        for feature in profile.findall('un:Feature', self.ns):
            profile_data['features'].append(self._parse_feature(feature))
        
        # 制裁条目引用
        for se_ref in profile.findall('un:SanctionsEntryReference', self.ns):
            profile_data['sanctions_entries'].append(
                int(se_ref.get('SanctionsEntryID'))
            )
        
        return profile_data
    
    def _parse_identity(self, identity) -> Dict:
        """解析身份"""
        return {
            'id': int(identity.get('ID')),
            'fixed_ref': identity.get('FixedRef'),
            'primary': identity.get('Primary') == 'true',
            'false': identity.get('False') == 'true',
            'aliases': [
                self._parse_alias(alias)
                for alias in identity.findall('un:Alias', self.ns)
            ]
        }
    
    def _parse_alias(self, alias) -> Dict:
        """解析别名"""
        alias_type_id = int(alias.get('AliasTypeID'))
        
        return {
            'fixed_ref': alias.get('FixedRef'),
            'type': self.ref_values.alias_types.get(alias_type_id),
            'type_id': alias_type_id,
            'primary': alias.get('Primary') == 'true',
            'low_quality': alias.get('LowQuality') == 'true',
            'documented_names': [
                self._parse_documented_name(dn)
                for dn in alias.findall('un:DocumentedName', self.ns)
            ]
        }
    
    def _parse_documented_name(self, dn) -> Dict:
        """解析文档化名称"""
        name_parts = []
        
        for dnp in dn.findall('un:DocumentedNamePart', self.ns):
            npv = dnp.find('un:NamePartValue', self.ns)
            if npv is not None:
                name_parts.append(npv.text)
        
        return {
            'id': int(dn.get('ID')),
            'fixed_ref': dn.get('FixedRef'),
            'full_name': ' '.join(name_parts),
            'name_parts': name_parts
        }
    
    def _parse_feature(self, feature) -> Dict:
        """解析特征"""
        feature_type_id = int(feature.get('FeatureTypeID'))
        
        return {
            'id': int(feature.get('ID')),
            'type': self.ref_values.feature_types.get(feature_type_id),
            'type_id': feature_type_id,
            'versions': [
                self._parse_feature_version(fv)
                for fv in feature.findall('un:FeatureVersion', self.ns)
            ]
        }
    
    def _parse_feature_version(self, fv) -> Dict:
        """解析特征版本"""
        details = []
        
        for vd in fv.findall('un:VersionDetail', self.ns):
            details.append({
                'type_id': int(vd.get('DetailTypeID')),
                'value': vd.text
            })
        
        return {
            'id': int(fv.get('ID')),
            'reliability_id': int(fv.get('ReliabilityID')),
            'details': details
        }
    
    def parse_sanctions_entries(self) -> List[Dict]:
        """解析制裁条目"""
        entries = []
        
        se_list = self.root.find('un:SanctionsEntries', self.ns)
        if se_list is None:
            return entries
        
        for se in se_list.findall('un:SanctionsEntry', self.ns):
            entry = {
                'id': int(se.get('ID')),
                'profile_id': int(se.get('ProfileID')),
                'list_id': se.get('ListID'),
                'entry_profile_ref': se.get('EntryProfileRef'),
                'events': [],
                'measures': [],
                'supporting_info': []
            }
            
            # 条目事件
            for ee in se.findall('un:EntryEvent', self.ns):
                entry['events'].append({
                    'id': int(ee.get('ID')),
                    'type_id': int(ee.get('EntryEventTypeID')),
                    'legal_basis_id': ee.get('LegalBasisID')
                })
            
            # 制裁措施
            for sm in se.findall('un:SanctionsMeasure', self.ns):
                entry['measures'].append({
                    'id': int(sm.get('ID')),
                    'type_id': int(sm.get('SanctionsTypeID'))
                })
            
            # 支持信息
            for si in se.findall('un:SupportingInfo', self.ns):
                text_elem = si.find('un:Text', self.ns)
                url_elem = si.find('un:DirectURL', self.ns)
                
                entry['supporting_info'].append({
                    'id': int(si.get('ID')),
                    'type_id': int(si.get('SupInfoTypeID')),
                    'text': text_elem.text if text_elem is not None else None,
                    'url': url_elem.text if url_elem is not None else None
                })
            
            entries.append(entry)
        
        return entries

# 使用示例
if __name__ == '__main__':
    parser = OFACAdvancedXMLParser('data/sdn_advanced.xml')
    
    print("参考值集:")
    print(f"  别名类型: {len(parser.ref_values.alias_types)}")
    print(f"  国家: {len(parser.ref_values.countries)}")
    print(f"  制裁项目: {len(parser.ref_values.sanctions_programs)}")
    
    parties = parser.parse_distinct_parties()
    print(f"\n主体数: {len(parties)}")
    
    entries = parser.parse_sanctions_entries()
    print(f"制裁条目数: {len(entries)}")
```

---

## 六、数据库设计建议

### 6.1 基于XML的数据库表结构

```sql
-- ============================================================================
-- SDN 主表
-- ============================================================================
CREATE TABLE sdn_entries (
    uid INTEGER PRIMARY KEY,
    first_name VARCHAR(200),
    last_name VARCHAR(350) NOT NULL,
    title VARCHAR(200),
    sdn_type VARCHAR(20) NOT NULL,  -- Individual/Entity/Vessel
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 制裁项目关联表
-- ============================================================================
CREATE TABLE sdn_programs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sdn_uid INTEGER NOT NULL,
    program_code VARCHAR(50) NOT NULL,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid),
    UNIQUE(sdn_uid, program_code)
);

-- ============================================================================
-- 证件表
-- ============================================================================
CREATE TABLE sdn_ids (
    uid INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    id_type VARCHAR(50),
    id_number VARCHAR(100),
    id_country VARCHAR(100),
    issue_date VARCHAR(50),
    expiration_date VARCHAR(50),
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 别名表
-- ============================================================================
CREATE TABLE sdn_aliases (
    uid INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    alias_type VARCHAR(20),  -- aka/fka/nka
    category VARCHAR(20),     -- strong/weak
    first_name VARCHAR(200),
    last_name VARCHAR(350),
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 地址表
-- ============================================================================
CREATE TABLE sdn_addresses (
    uid INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    address1 VARCHAR(500),
    address2 VARCHAR(500),
    address3 VARCHAR(500),
    city VARCHAR(200),
    state_or_province VARCHAR(200),
    postal_code VARCHAR(50),
    country VARCHAR(100),
    region VARCHAR(100),
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 国籍表
-- ============================================================================
CREATE TABLE sdn_nationalities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sdn_uid INTEGER NOT NULL,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 公民身份表
-- ============================================================================
CREATE TABLE sdn_citizenships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sdn_uid INTEGER NOT NULL,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 出生日期表
-- ============================================================================
CREATE TABLE sdn_dates_of_birth (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sdn_uid INTEGER NOT NULL,
    date_of_birth VARCHAR(50),
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 出生地表
-- ============================================================================
CREATE TABLE sdn_places_of_birth (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sdn_uid INTEGER NOT NULL,
    place_of_birth VARCHAR(500),
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 船只信息表
-- ============================================================================
CREATE TABLE sdn_vessel_info (
    sdn_uid INTEGER PRIMARY KEY,
    call_sign VARCHAR(20),
    vessel_type VARCHAR(50),
    vessel_flag VARCHAR(100),
    vessel_owner VARCHAR(300),
    tonnage INTEGER,
    gross_registered_tonnage INTEGER,
    FOREIGN KEY (sdn_uid) REFERENCES sdn_entries(uid)
);

-- ============================================================================
-- 索引
-- ============================================================================
CREATE INDEX idx_sdn_name ON sdn_entries(last_name, first_name);
CREATE INDEX idx_sdn_type ON sdn_entries(sdn_type);
CREATE INDEX idx_sdn_programs ON sdn_programs(program_code);
CREATE INDEX idx_sdn_aliases_name ON sdn_aliases(last_name, first_name);
CREATE INDEX idx_sdn_addresses_country ON sdn_addresses(country);
CREATE INDEX idx_sdn_ids_number ON sdn_ids(id_number);
```

---

## 七、总结

### 7.1 格式选择建议

| 需求场景 | 推荐格式 | 原因 |
|---------|---------|------|
| **简单集成** | 基础XML | 结构清晰，易于解析 |
| **数据库导入** | CSV | 直接导入，处理简单 |
| **复杂关系分析** | Advanced XML | 完整的关系数据 |
| **生产环境** | Enhanced XML | 最完整的数据集 ⭐ |

### 7.2 关键注意事项

1. **Null值处理**: 所有格式使用 `-0-` 表示null
2. **弱别名**: CSV/FF中用引号括起，XML中有category标记
3. **溢出数据**: Remarks超过1000字符时查看comments文件
4. **字段关联**: CSV通过ent_num关联，XML通过ID引用
5. **数据更新**: 使用Version和DeltaAction追踪变化

---

**文档版本**: v1.0  
**创建日期**: 2025-10-15  
**基于**: OFAC官方XSD和数据规范

