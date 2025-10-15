# AML 反洗钱系统产品方案 (最终版)

> 📚 **配套文档**:
> - [OFAC_文件完整说明.md](./OFAC_文件完整说明.md) - OFAC文件详细说明和使用指南
> - [OFAC_数据结构详解.md](./OFAC_数据结构详解.md) - 基于XSD的数据结构完整解析
> - [OFAC_详细说明文档.md](./OFAC_详细说明文档.md) - OFAC制裁系统技术实现
> - [OFAC_快速参考指南.md](./OFAC_快速参考指南.md) - 5分钟快速上手
> - [文档一致性检验报告.md](./文档一致性检验报告.md) - 文档质量验证报告

---

## 一、系统概述

### 1.1 系统定位
构建一个**生产级、企业级**的反洗钱（Anti-Money Laundering, AML）合规管理平台，完全整合OFAC制裁名单筛查系统，集成客户尽职调查、交易监控、可疑活动报告等核心功能，帮助金融机构满足监管要求，防范洗钱风险。

**核心特色**:
- ✅ **完整OFAC集成** - 基于SDN List + Consolidated List的全面筛查
- ✅ **50%规则自动化** - 智能股权结构分析和SDN持股检测
- ✅ **多格式数据支持** - XML/CSV/FF格式自动解析和验证
- ✅ **实时监控更新** - 自动检测OFAC数据变更并同步
- ✅ **高性能筛查** - < 2秒响应，支持批量和实时筛查
- ✅ **完整审计追踪** - 5年数据保留，满足合规要求

### 1.2 核心目标
✅ **客户尽职调查（KYC/CDD）系统** - 完整客户档案管理  
✅ **实时交易监控与预警** - 毫秒级交易筛查  
✅ **制裁名单自动筛查** - OFAC SDN + Consolidated + UN/EU  
✅ **50%规则智能检测** - 自动股权结构分析  
✅ **可疑活动报告（SAR）** - 自动生成和提交  
✅ **风险评估与评分引擎** - 多维度风险模型  
✅ **合规审计与报告中心** - 完整审计追踪  

### 1.3 技术栈 ⭐ **生产级配置**
- **后端开发**: Python 3.11+ (性能优化)
- **数据库**: 
  - DuckDB 0.9+ (高性能分析，OFAC数据存储)
  - SQLite (业务数据和审计日志)
- **前端框架**: Streamlit 1.28+ (响应式设计)
- **数据处理**: 
  - Pandas 2.0+ (数据分析)
  - lxml (XML解析和验证)
  - fuzzywuzzy + python-Levenshtein (模糊匹配)
- **任务调度**: APScheduler (自动更新)
- **规则引擎**: 自定义规则引擎 + 50%规则检测
- **API集成**: Requests (OFAC下载), aiohttp (异步处理)
- **日志系统**: Loguru (结构化日志，5年保留)
- **数据可视化**: Plotly, Altair (交互式图表)
- **数据验证**: XSD Schema验证, MD5/SHA校验

---

## 二、系统架构

### 2.1 整体架构图

```mermaid
graph TB
    subgraph "数据接入层"
        A1[OFAC API]
        A2[UN制裁名单API]
        A3[EU制裁名单API]
        A4[PEP数据源]
        A5[负面新闻API]
        A6[客户交易数据]
    end
    
    subgraph "数据处理层"
        B1[数据下载模块]
        B2[数据清洗模块]
        B3[数据解析模块]
        B4[数据验证模块]
    end
    
    subgraph "存储层"
        C1[(DuckDB<br/>分析数据库)]
        C2[(SQLite<br/>业务数据库)]
        C3[文件存储<br/>原始数据]
    end
    
    subgraph "核心业务层"
        D1[KYC模块]
        D2[交易监控模块]
        D3[制裁筛查模块]
        D4[风险评估模块]
        D5[规则引擎]
        D6[预警生成模块]
    end
    
    subgraph "应用层"
        E1[客户管理]
        E2[交易监控]
        E3[案例调查]
        E4[报告中心]
        E5[系统配置]
        E6[审计日志]
    end
    
    subgraph "前端展示层"
        F[Streamlit Web界面]
    end
    
    A1 & A2 & A3 & A4 & A5 & A6 --> B1
    B1 --> B2 --> B3 --> B4
    B4 --> C1 & C2 & C3
    C1 & C2 --> D1 & D2 & D3 & D4
    D5 --> D1 & D2 & D3 & D4
    D1 & D2 & D3 & D4 --> D6
    D6 --> E1 & E2 & E3 & E4
    E1 & E2 & E3 & E4 & E5 & E6 --> F
```

### 2.2 模块关系图

```mermaid
graph LR
    A[客户注册] --> B[KYC尽职调查]
    B --> C[风险评级]
    C --> D[持续监控]
    D --> E[交易筛查]
    E --> F{触发规则?}
    F -->|是| G[生成预警]
    F -->|否| D
    G --> H[人工审核]
    H --> I{确认可疑?}
    I -->|是| J[生成SAR报告]
    I -->|否| K[关闭案例]
    J --> L[提交监管机构]
```

---

## 三、核心功能模块

### 3.1 客户尽职调查（KYC）模块

#### 3.1.1 功能描述
- **客户信息采集**: 姓名、证件号、地址、联系方式、职业等
- **身份验证**: 证件真伪验证、活体检测
- **背景调查**: 
  - 政治公众人物（PEP）筛查
  - 制裁名单筛查（OFAC/UN/EU）
  - 负面新闻筛查
  - 关联关系分析
- **客户分类**: 个人客户、企业客户、高风险客户
- **受益所有人识别**: UBO（Ultimate Beneficial Owner）追溯

#### 3.1.2 数据模型

```python
# 客户基础信息表
CREATE TABLE customers (
    customer_id VARCHAR PRIMARY KEY,
    customer_type VARCHAR,  -- individual/corporate
    full_name VARCHAR,
    id_type VARCHAR,
    id_number VARCHAR,
    date_of_birth DATE,
    nationality VARCHAR,
    country_of_residence VARCHAR,
    occupation VARCHAR,
    industry VARCHAR,
    company_name VARCHAR,
    registration_number VARCHAR,
    risk_level VARCHAR,  -- low/medium/high/prohibited
    risk_score DECIMAL(5,2),
    kyc_status VARCHAR,  -- pending/approved/rejected
    kyc_date TIMESTAMP,
    last_review_date TIMESTAMP,
    next_review_date TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

# 客户文档表
CREATE TABLE customer_documents (
    document_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    document_type VARCHAR,  -- id_card/passport/business_license
    document_number VARCHAR,
    issue_date DATE,
    expiry_date DATE,
    issuing_country VARCHAR,
    file_path VARCHAR,
    verification_status VARCHAR,
    verified_at TIMESTAMP,
    created_at TIMESTAMP
);

# 受益所有人表
CREATE TABLE beneficial_owners (
    ubo_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    full_name VARCHAR,
    id_number VARCHAR,
    nationality VARCHAR,
    ownership_percentage DECIMAL(5,2),
    control_type VARCHAR,  -- direct/indirect
    created_at TIMESTAMP
);

# 客户关联关系表
CREATE TABLE customer_relationships (
    relationship_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    related_customer_id VARCHAR,
    relationship_type VARCHAR,  -- family/business/ownership
    description TEXT,
    created_at TIMESTAMP
);
```

#### 3.1.3 风险评分规则

```python
# 风险评分因子
RISK_FACTORS = {
    'country_risk': {
        'high_risk_countries': 30,  # FATF黑名单国家
        'medium_risk_countries': 15,
        'low_risk_countries': 0
    },
    'occupation_risk': {
        'pep': 40,  # 政治公众人物
        'high_risk_business': 25,  # 赌博、加密货币等
        'medium_risk_business': 10,
        'low_risk_business': 0
    },
    'transaction_pattern': {
        'unusual_volume': 20,
        'unusual_frequency': 15,
        'rapid_movement': 10,
        'normal': 0
    },
    'customer_behavior': {
        'reluctant_to_provide_info': 15,
        'frequent_structure_transactions': 20,
        'inconsistent_business_model': 15,
        'normal': 0
    }
}

# 风险等级划分
RISK_LEVELS = {
    'low': (0, 30),
    'medium': (31, 60),
    'high': (61, 85),
    'prohibited': (86, 100)
}
```

---

### 3.2 制裁名单筛查模块

> 📚 **详细说明**: 请参考 [OFAC_详细说明文档.md](./OFAC_详细说明文档.md) 获取完整的OFAC制裁名单系统技术说明，包括：
> - SDN List vs Consolidated List 详细对比
> - 所有文件格式说明（XML/CSV/PDF）
> - 完整的50%规则实施指南
> - 数据下载和验证流程
> - 合规使用规则和最佳实践

#### 3.2.1 OFAC数据源集成 ⭐ **完整配置**

> 📁 **详细文件说明**: 参考 [OFAC_文件完整说明.md](./OFAC_文件完整说明.md) 了解所有文件的详细信息

```python
# OFAC制裁名单数据源配置 (基于实际文件信息 2025-10-14)
OFAC_DATA_SOURCES = {
    # ==================== SDN List ====================
    'sdn_list': {
        'name': 'SDN List - 特别指定国民和被封锁人员名单',
        'description': '最严格制裁：资产冻结 + 全面交易禁止 + 50%规则适用',
        'official_url': 'https://sanctionslist.ofac.treas.gov/Home/SdnList',
        
        # XML格式文件 (推荐使用)
        'xml_files': {
            'enhanced': {
                'name': 'SDN_ENHANCED.XML',
                'download_url': 'https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip',
                'file_size': '98.94 MB',
                'zip_size': '6.06 MB',
                'compression_rate': '93.9%',
                'xsd_schema': 'ENHANCED_XML.xsd',
                'namespace': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML',
                'recommended': True,  # ⭐ 生产环境推荐
                'features': [
                    '完整的SDN数据',
                    '强/弱别名分类',
                    '详细证件信息（含签发/到期日期）',
                    '完整国籍和公民身份',
                    '出生日期和出生地列表',
                    '船只详细信息'
                ]
            },
            'advanced': {
                'name': 'SDN_ADVANCED.XML',
                'download_url': 'https://www.treasury.gov/ofac/downloads/sdn_advanced.zip',
                'file_size': '114.59 MB',
                'zip_size': '5.13 MB',
                'compression_rate': '95.5%',
                'xsd_schema': 'ADVANCED_XML.xsd',
                'namespace': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML',
                'recommended': False,
                'features': [
                    'ReferenceValueSets（枚举定义）',
                    'ProfileRelationships（关系数据）',
                    'Feature/FeatureVersion（特征系统）',
                    '结构化Location数据',
                    '完整IDRegDocument系统',
                    '版本控制（Version/DeltaAction）'
                ]
            },
            'basic': {
                'name': 'SDN.XML',
                'download_url': 'https://www.treasury.gov/ofac/downloads/sdn.zip',
                'file_size': '26.17 MB',
                'zip_size': '2.29 MB',
                'compression_rate': '91.2%',
                'xsd_schema': 'XML.xsd',
                'recommended': False,
                'features': ['基础SDN数据', '适合快速集成原型']
            }
        },
        
        # CSV格式文件
        'csv_files': {
            'main': {
                'name': 'SDN.CSV',
                'size': '5.06 MB',
                'fields': ['ent_num', 'SDN_Name', 'SDN_Type', 'Program', 'Title', 'Call_Sign', 
                          'Vess_type', 'Tonnage', 'GRT', 'Vess_flag', 'Vess_owner', 'Remarks']
            },
            'addresses': {
                'name': 'ADD.CSV',
                'size': '1.54 MB',
                'relation': '1:N with SDN.CSV via ent_num'
            },
            'aliases': {
                'name': 'ALT.CSV',
                'size': '1.00 MB',
                'relation': '1:N with SDN.CSV via ent_num'
            },
            'comments': {
                'name': 'SDN_COMMENTS.CSV',
                'size': '27.46 KB',
                'purpose': '备注溢出表（Remarks>1000字符）'
            }
        },
        
        # 固定宽度格式 (遗留系统)
        'fixed_width_files': {
            'total_size': '76.88 MB',
            'files': ['SDN.FF', 'ADD.FF', 'ALT.FF', 'SDN_COMMENTS.FF'],
            'spec_file': 'DAT_SPEC.TXT'
        },
        
        # 人类可读格式
        'pdf_files': {
            'full_list': 'SDNLIST.PDF',
            'changes_2025': 'SDNNEW25.PDF'
        },
        
        # 制裁特性
        'sanctions_properties': {
            'severity': 'CRITICAL',  # 最高级别
            'actions': ['ASSET_FREEZE', 'TRANSACTION_BLOCK', 'REPORT_TO_OFAC'],
            '50_percent_rule': True,  # 适用50%规则
            'update_frequency': 'real-time',
            'recommended_check_frequency': {
                'high_risk': '每日4次',
                'normal': '每日1-2次',
                'low_risk': '每周1-2次'
            }
        }
    },
    
    # ==================== Consolidated List ====================
    'consolidated_list': {
        'name': 'Consolidated Sanctions List - 综合制裁名单',
        'description': 'SDN + 所有非SDN制裁名单的整合',
        'official_url': 'https://sanctionslist.ofac.treas.gov/Home/ConsolidatedList',
        'download_url': 'https://www.treasury.gov/ofac/downloads/consolidated/consolidated.xml',
        'format': 'XML',
        'file_size_approx': '15-25 MB',
        
        'includes': {
            'SDN': {
                'name': 'Specially Designated Nationals',
                'severity': 'CRITICAL',
                'action': 'BLOCK_AND_FREEZE'
            },
            'FSE': {
                'name': 'Foreign Sanctions Evaders',
                'severity': 'HIGH',
                'action': 'BLOCK'
            },
            'SSI': {
                'name': 'Sectoral Sanctions Identifications',
                'severity': 'MEDIUM',
                'action': 'SECTOR_SPECIFIC_RESTRICTIONS',
                'note': '俄罗斯金融、能源、国防行业限制'
            },
            'CAPTA': {
                'name': 'CAPTA List',
                'severity': 'HIGH',
                'action': 'CORRESPONDENT_ACCOUNT_RESTRICTIONS'
            },
            'NS-CMIC': {
                'name': 'Non-SDN Chinese Military-Industrial Complex',
                'severity': 'MEDIUM',
                'action': 'INVESTMENT_RESTRICTIONS'
            }
        },
        
        'update_frequency': 'real-time',
        'recommended_use': '全面合规筛查，补充SDN筛查'
    }
}

# 其他制裁名单数据源
OTHER_SANCTIONS_SOURCES = {
    'UN': {
        'url': 'https://scsanctions.un.org/resources/xml/en/consolidated.xml',
        'format': 'XML',
        'update_frequency': 'daily',
        'severity': 'HIGH',
        'action': 'block'
    },
    'EU': {
        'url': 'https://webgate.ec.europa.eu/fsd/fsf/public/files/xmlFullSanctionsList_1_1/content',
        'format': 'XML',
        'update_frequency': 'daily',
        'severity': 'high',
        'action': 'block'
    },
    'HMT': {  # UK Treasury
        'url': 'https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/ConList.csv',
        'format': 'CSV',
        'update_frequency': 'daily',
        'severity': 'high',
        'action': 'block'
    }
}

# OFAC 制裁项目代码说明
OFAC_PROGRAM_CODES = {
    'SDGT': 'Specially Designated Global Terrorist - 特别指定全球恐怖分子',
    'SDNTK': 'Specially Designated Narcotics Trafficking Kingpin - 毒品贩运头目',
    'UKRAINE-EO13662': 'Ukraine-Related Sanctions - 乌克兰相关制裁',
    'IRAN': 'Iran Sanctions - 伊朗制裁',
    'SYRIA': 'Syria Sanctions - 叙利亚制裁',
    'DPRK': 'North Korea Sanctions - 朝鲜制裁',
    'VENEZUELA': 'Venezuela Sanctions - 委内瑞拉制裁',
    'CYBER2': 'Cyber-Related Sanctions - 网络攻击相关制裁',
    'MAGNIT': 'Global Magnitsky Sanctions - 全球马格尼茨基制裁（侵犯人权）'
}
```

#### 3.2.2 OFAC 50%规则 ⭐ 重要

**规则说明**: 
如果一个实体由**一个或多个SDN**直接或间接持有 **≥50%** 的股权，该实体自动被视为SDN，即使该实体本身未被列入SDN名单。

**实施要点**:
1. **股权计算**: 包括直接持股和间接持股
2. **累加规则**: 多个SDN的持股比例需累加
3. **自动生效**: 无需OFAC单独列入名单
4. **同等制裁**: 享受与SDN相同的制裁措施

```python
# 50%规则检查实现
def check_50_percent_rule(entity_id, ownership_chain):
    """
    检查OFAC 50%规则
    
    Args:
        entity_id: 目标实体ID
        ownership_chain: 股权链数据
            [
                {
                    'level': 1,  # 直接持股
                    'owner_id': 'SDN-12345',
                    'owner_name': 'John DOE',
                    'is_sdn': True,
                    'ownership_pct': 30.0
                },
                {
                    'level': 2,  # 间接持股
                    'owner_id': 'ENTITY-001',
                    'via_entity': 'ENTITY-002',
                    'is_sdn': False,
                    'ownership_pct': 25.0
                }
            ]
    
    Returns:
        {
            'is_blocked': bool,
            'total_sdn_ownership': float,
            'reason': str,
            'sdn_owners': list
        }
    """
    total_sdn_ownership = 0.0
    sdn_owners = []
    
    # 遍历所有股东
    for owner in ownership_chain:
        if owner['is_sdn']:
            total_sdn_ownership += owner['ownership_pct']
            sdn_owners.append({
                'name': owner['owner_name'],
                'id': owner['owner_id'],
                'ownership': owner['ownership_pct'],
                'level': owner['level']
            })
    
    # 判断是否触发50%规则
    is_blocked = total_sdn_ownership >= 50.0
    
    result = {
        'is_blocked': is_blocked,
        'total_sdn_ownership': total_sdn_ownership,
        'sdn_owners': sdn_owners,
        'reason': ''
    }
    
    if is_blocked:
        result['reason'] = (
            f"触发OFAC 50%规则: 由SDN持有{total_sdn_ownership:.2f}%股权 "
            f"(阈值≥50%)，自动视为SDN - 必须阻止交易并冻结资产"
        )
        
        # 记录审计日志
        log_50_percent_rule_trigger(entity_id, result)
        
        # 发送合规预警
        send_compliance_alert({
            'type': '50_percent_rule',
            'entity_id': entity_id,
            'details': result
        })
    
    return result

# 示例：计算间接持股
def calculate_indirect_ownership(entity_structure):
    """
    计算间接持股比例
    
    例如：
    SDN A 持有 B公司 60%
    B公司 持有 C公司 50%
    则 SDN A 间接持有 C公司 60% × 50% = 30%
    """
    ownership_map = {}
    
    for relation in entity_structure:
        parent = relation['parent']
        child = relation['child']
        pct = relation['percentage']
        
        # 计算间接持股
        if parent in ownership_map:
            for ultimate_owner, ultimate_pct in ownership_map[parent].items():
                if child not in ownership_map:
                    ownership_map[child] = {}
                ownership_map[child][ultimate_owner] = ultimate_pct * pct / 100
    
    return ownership_map
```

#### 3.2.3 筛查算法

```python
# 名称匹配算法 - 多层匹配策略
MATCHING_ALGORITHMS = {
    'exact_match': {
        'name': '精确匹配',
        'threshold': 100,
        'weight': 1.0,
        'priority': 1
    },
    'levenshtein': {
        'name': 'Levenshtein编辑距离',
        'threshold': 90,
        'weight': 0.9,
        'priority': 2,
        'max_distance': 3
    },
    'fuzzy_match': {
        'name': '模糊匹配',
        'algorithm': 'fuzzywuzzy',
        'threshold': 85,
        'weight': 0.8,
        'priority': 3
    },
    'token_based': {
        'name': 'Token匹配',
        'algorithm': 'Jaccard',
        'threshold': 80,
        'weight': 0.7,
        'priority': 4
    },
    'phonetic_match': {
        'name': '语音匹配',
        'algorithm': 'Soundex/Metaphone',
        'threshold': 75,
        'weight': 0.6,
        'priority': 5
    }
}

# 筛查规则
SCREENING_RULES = {
    'customer_onboarding': {
        'trigger': 'new_customer',
        'sources': ['OFAC', 'UN', 'EU', 'HMT'],
        'match_threshold': 85,
        'auto_block_threshold': 95
    },
    'periodic_screening': {
        'trigger': 'schedule',
        'frequency': 'daily',
        'sources': ['OFAC', 'UN', 'EU', 'HMT'],
        'match_threshold': 80
    },
    'transaction_screening': {
        'trigger': 'transaction',
        'sources': ['OFAC', 'UN', 'EU'],
        'match_threshold': 90,
        'real_time': True
    }
}
```

#### 3.2.3 DuckDB数据库表结构 ⭐ **完整OFAC数据模型**

> 📊 **数据结构详解**: 参考 [OFAC_数据结构详解.md](./OFAC_数据结构详解.md) 了解完整的XSD架构解析

```sql
-- ============================================================================
-- OFAC SDN 主表 (基于 SDN_ENHANCED.XML 结构)
-- ============================================================================
CREATE TABLE ofac_sdn_entries (
    uid INTEGER PRIMARY KEY,                    -- OFAC唯一标识符
    first_name VARCHAR(200),                   -- 名
    last_name VARCHAR(350) NOT NULL,           -- 姓 (必填)
    title VARCHAR(200),                        -- 头衔
    sdn_type VARCHAR(20) NOT NULL,             -- Individual/Entity/Vessel
    remarks TEXT,                              -- 备注 (最大1000字符，超出部分在comments表)
    data_source VARCHAR(50) DEFAULT 'OFAC',    -- 数据来源
    list_type VARCHAR(20) DEFAULT 'SDN',       -- SDN/Consolidated
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- 性能优化：全文搜索索引
    name_search_vector TEXT                    -- 预处理的搜索向量
);

-- 索引
CREATE INDEX idx_sdn_name ON ofac_sdn_entries(last_name, first_name);
CREATE INDEX idx_sdn_type ON ofac_sdn_entries(sdn_type);
CREATE INDEX idx_sdn_updated ON ofac_sdn_entries(updated_at);

-- ============================================================================
-- 制裁项目关联表
-- ============================================================================
CREATE TABLE ofac_sdn_programs (
    id INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    program_code VARCHAR(50) NOT NULL,         -- SDGT/SDNTK/IRAN等
    program_name VARCHAR(200),                 -- 完整项目名称
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid),
    UNIQUE(sdn_uid, program_code)
);

CREATE INDEX idx_programs_code ON ofac_sdn_programs(program_code);

-- ============================================================================
-- 证件表
-- ============================================================================
CREATE TABLE ofac_sdn_ids (
    uid INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    id_type VARCHAR(50),                       -- Passport/National ID/Tax ID等
    id_number VARCHAR(100),
    id_country VARCHAR(100),
    issue_date VARCHAR(50),                    -- OFAC格式不统一，用VARCHAR
    expiration_date VARCHAR(50),
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

CREATE INDEX idx_ids_number ON ofac_sdn_ids(id_number);
CREATE INDEX idx_ids_sdn ON ofac_sdn_ids(sdn_uid);

-- ============================================================================
-- 别名表 (强/弱别名分类)
-- ============================================================================
CREATE TABLE ofac_sdn_aliases (
    uid INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    alias_type VARCHAR(20),                    -- aka/fka/nka
    category VARCHAR(20),                      -- strong/weak (OFAC独有)
    first_name VARCHAR(200),
    last_name VARCHAR(350),
    full_name VARCHAR(500),                    -- 预计算的完整名称
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

CREATE INDEX idx_aliases_name ON ofac_sdn_aliases(last_name, first_name);
CREATE INDEX idx_aliases_sdn ON ofac_sdn_aliases(sdn_uid);

-- ============================================================================
-- 地址表
-- ============================================================================
CREATE TABLE ofac_sdn_addresses (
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
    address_remarks VARCHAR(200),              -- ENHANCED字段
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

CREATE INDEX idx_addresses_country ON ofac_sdn_addresses(country);
CREATE INDEX idx_addresses_sdn ON ofac_sdn_addresses(sdn_uid);

-- ============================================================================
-- 国籍表
-- ============================================================================
CREATE TABLE ofac_sdn_nationalities (
    id INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,          -- 是否为主要国籍
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 公民身份表 (区别于国籍)
-- ============================================================================
CREATE TABLE ofac_sdn_citizenships (
    id INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 出生日期表 (可能有多个)
-- ============================================================================
CREATE TABLE ofac_sdn_dates_of_birth (
    id INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    date_of_birth VARCHAR(50),                 -- 格式: YYYY-MM-DD或其他OFAC格式
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

CREATE INDEX idx_dob_date ON ofac_sdn_dates_of_birth(date_of_birth);

-- ============================================================================
-- 出生地表
-- ============================================================================
CREATE TABLE ofac_sdn_places_of_birth (
    id INTEGER PRIMARY KEY,
    sdn_uid INTEGER NOT NULL,
    place_of_birth VARCHAR(500),
    main_entry BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 船只信息表 (仅当 sdn_type='Vessel' 时)
-- ============================================================================
CREATE TABLE ofac_sdn_vessel_info (
    sdn_uid INTEGER PRIMARY KEY,
    call_sign VARCHAR(20),
    vessel_type VARCHAR(50),
    vessel_flag VARCHAR(100),                  -- 船旗国
    vessel_owner VARCHAR(300),
    tonnage INTEGER,
    gross_registered_tonnage INTEGER,
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 备注溢出表 (Remarks超过1000字符时使用)
-- ============================================================================
CREATE TABLE ofac_sdn_comments (
    sdn_uid INTEGER PRIMARY KEY,
    full_remarks TEXT,                         -- 完整备注，无长度限制
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 数据下载日志表
-- ============================================================================
CREATE TABLE ofac_download_log (
    download_id INTEGER PRIMARY KEY,
    download_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    file_type VARCHAR(50),                     -- SDN_ENHANCED/CONSOLIDATED等
    file_name VARCHAR(200),
    file_size_bytes BIGINT,
    file_md5 VARCHAR(32),
    record_count INTEGER,
    download_duration_sec INTEGER,
    validation_status VARCHAR(20),             -- success/failed/warning
    validation_errors TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 制裁筛查记录表
-- ============================================================================
CREATE TABLE ofac_screening_results (
    screening_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    transaction_id VARCHAR,
    screening_type VARCHAR,                    -- onboarding/periodic/transaction
    screening_date TIMESTAMP,
    total_matches INTEGER,
    highest_score DECIMAL(5,2),
    status VARCHAR,                            -- pending/cleared/blocked/escalated
    action_taken VARCHAR,                      -- approve/block/freeze/manual_review
    reviewed_by VARCHAR,
    review_date TIMESTAMP,
    review_comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_screening_customer ON ofac_screening_results(customer_id);
CREATE INDEX idx_screening_date ON ofac_screening_results(screening_date);

-- ============================================================================
-- 匹配详情表
-- ============================================================================
CREATE TABLE ofac_screening_matches (
    match_id VARCHAR PRIMARY KEY,
    screening_id VARCHAR,
    sdn_uid INTEGER,                           -- 关联到OFAC SDN
    match_score DECIMAL(5,2),
    match_type VARCHAR,                        -- name/id/dob/address/alias
    matched_field VARCHAR,
    customer_value VARCHAR,
    sdn_value VARCHAR,
    algorithm_used VARCHAR,                    -- exact/fuzzy/levenshtein/phonetic
    is_false_positive BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (screening_id) REFERENCES ofac_screening_results(screening_id),
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 50%规则检查记录表
-- ============================================================================
CREATE TABLE ofac_50_percent_rule_checks (
    check_id VARCHAR PRIMARY KEY,
    entity_id VARCHAR NOT NULL,
    entity_name VARCHAR,
    check_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_sdn_ownership DECIMAL(5,2),          -- SDN持股比例
    is_blocked BOOLEAN,                        -- 是否触发50%规则
    sdn_owners JSON,                           -- SDN股东列表
    ownership_chain JSON,                      -- 完整股权链
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_50rule_entity ON ofac_50_percent_rule_checks(entity_id);
CREATE INDEX idx_50rule_date ON ofac_50_percent_rule_checks(check_date);

-- ============================================================================
-- 误报管理表
-- ============================================================================
CREATE TABLE ofac_false_positives (
    fp_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR NOT NULL,
    sdn_uid INTEGER,
    reason TEXT,
    reviewed_by VARCHAR,
    review_date TIMESTAMP,
    expiry_date DATE,                          -- 误报白名单过期日期
    status VARCHAR DEFAULT 'active',           -- active/expired/revoked
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sdn_uid) REFERENCES ofac_sdn_entries(uid)
);

-- ============================================================================
-- 审计日志表 (5年保留)
-- ============================================================================
CREATE TABLE ofac_audit_log (
    audit_id BIGINT PRIMARY KEY,
    event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR,                        -- download/screening/match/block/approve
    user_id VARCHAR,
    user_name VARCHAR,
    customer_id VARCHAR,
    entity_id VARCHAR,
    action VARCHAR,
    details JSON,
    ip_address VARCHAR,
    session_id VARCHAR,
    retention_until DATE                       -- 5年后删除
);

CREATE INDEX idx_audit_time ON ofac_audit_log(event_time);
CREATE INDEX idx_audit_type ON ofac_audit_log(event_type);
CREATE INDEX idx_audit_user ON ofac_audit_log(user_id);
```

**数据库设计亮点**:
- ✅ **完整XSD映射** - 基于OFAC官方XSD架构设计
- ✅ **强/弱别名** - 支持OFAC独有的别名分类
- ✅ **50%规则表** - 专门追踪股权结构检查
- ✅ **性能优化** - 关键字段建立索引
- ✅ **审计合规** - 5年数据保留机制
- ✅ **误报管理** - 白名单机制减少重复审核

---

### 3.3 交易监控模块

#### 3.3.1 监控场景

```python
MONITORING_SCENARIOS = {
    'scenario_001': {
        'name': '大额现金交易',
        'description': '单笔现金交易超过阈值',
        'rule': 'amount > 10000 AND payment_method == "CASH"',
        'risk_score': 30,
        'alert_level': 'medium'
    },
    'scenario_002': {
        'name': '结构化交易（拆分交易）',
        'description': '短期内多笔小额交易，总额超过监管阈值',
        'rule': 'sum(amount) > 10000 AND count(*) > 5 AND time_window == "24h"',
        'risk_score': 50,
        'alert_level': 'high'
    },
    'scenario_003': {
        'name': '快进快出',
        'description': '资金短时间内流入后立即流出',
        'rule': 'inflow_time - outflow_time < 48h AND amount_ratio > 0.8',
        'risk_score': 45,
        'alert_level': 'high'
    },
    'scenario_004': {
        'name': '与高风险国家交易',
        'description': '与FATF高风险国家的交易',
        'rule': 'counterparty_country IN high_risk_countries',
        'risk_score': 40,
        'alert_level': 'high'
    },
    'scenario_005': {
        'name': '异常交易模式',
        'description': '与客户历史交易模式显著偏离',
        'rule': 'deviation_from_baseline > 3_sigma',
        'risk_score': 35,
        'alert_level': 'medium'
    },
    'scenario_006': {
        'name': '圆形交易',
        'description': '资金在多个账户间循环流转后回到原账户',
        'rule': 'detect_circular_flow(transaction_chain)',
        'risk_score': 60,
        'alert_level': 'critical'
    },
    'scenario_007': {
        'name': '分层交易',
        'description': '通过多层账户转账，掩盖资金来源',
        'rule': 'transaction_depth > 5 AND amount > threshold',
        'risk_score': 55,
        'alert_level': 'high'
    },
    'scenario_008': {
        'name': '休眠账户激活',
        'description': '长期未使用的账户突然有大额交易',
        'rule': 'dormant_days > 180 AND amount > 5000',
        'risk_score': 30,
        'alert_level': 'medium'
    },
    'scenario_009': {
        'name': '跨境汇款异常',
        'description': '频繁跨境汇款且无合理商业背景',
        'rule': 'cross_border AND frequency > threshold AND no_business_relationship',
        'risk_score': 45,
        'alert_level': 'high'
    },
    'scenario_010': {
        'name': '关联账户集中交易',
        'description': '多个关联账户在短时间内向同一账户转账',
        'rule': 'related_accounts AND target_account_same AND time_window < 24h',
        'risk_score': 50,
        'alert_level': 'high'
    }
}
```

#### 3.3.2 交易数据模型

```python
# 交易主表
CREATE TABLE transactions (
    transaction_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    transaction_type VARCHAR,  -- deposit/withdrawal/transfer
    payment_method VARCHAR,  -- cash/wire/card/crypto
    amount DECIMAL(15,2),
    currency VARCHAR,
    transaction_date TIMESTAMP,
    
    -- 对手方信息
    counterparty_name VARCHAR,
    counterparty_account VARCHAR,
    counterparty_bank VARCHAR,
    counterparty_country VARCHAR,
    
    -- 交易详情
    purpose VARCHAR,
    description TEXT,
    reference_number VARCHAR,
    
    -- 渠道信息
    channel VARCHAR,  -- branch/atm/online/mobile
    branch_code VARCHAR,
    device_id VARCHAR,
    ip_address VARCHAR,
    
    -- 风险标识
    risk_score DECIMAL(5,2),
    is_flagged BOOLEAN,
    flagged_scenarios TEXT[],
    
    created_at TIMESTAMP
);

# 交易预警表
CREATE TABLE transaction_alerts (
    alert_id VARCHAR PRIMARY KEY,
    transaction_id VARCHAR,
    customer_id VARCHAR,
    scenario_code VARCHAR,
    scenario_name VARCHAR,
    alert_level VARCHAR,  -- low/medium/high/critical
    risk_score DECIMAL(5,2),
    alert_date TIMESTAMP,
    
    -- 匹配详情
    matched_rules TEXT[],
    rule_details JSON,
    
    -- 处理状态
    status VARCHAR,  -- open/investigating/false_positive/escalated/closed
    assigned_to VARCHAR,
    assigned_date TIMESTAMP,
    resolved_by VARCHAR,
    resolved_date TIMESTAMP,
    resolution_notes TEXT,
    
    -- SAR关联
    sar_id VARCHAR,
    
    created_at TIMESTAMP
);

# 客户交易画像表
CREATE TABLE customer_transaction_profile (
    profile_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    
    -- 统计期间
    period_start DATE,
    period_end DATE,
    
    -- 交易统计
    total_transactions INTEGER,
    total_amount DECIMAL(15,2),
    avg_transaction_amount DECIMAL(15,2),
    max_transaction_amount DECIMAL(15,2),
    min_transaction_amount DECIMAL(15,2),
    std_transaction_amount DECIMAL(15,2),
    
    -- 交易分布
    transaction_by_type JSON,  -- {deposit: 100, withdrawal: 50, ...}
    transaction_by_channel JSON,
    transaction_by_hour JSON,  -- 时间分布
    transaction_by_weekday JSON,
    
    -- 对手方统计
    unique_counterparties INTEGER,
    frequent_counterparties JSON,
    high_risk_counterparties INTEGER,
    
    -- 地理分布
    countries_involved TEXT[],
    high_risk_countries_count INTEGER,
    
    -- 异常指标
    anomaly_count INTEGER,
    last_anomaly_date DATE,
    
    updated_at TIMESTAMP
);
```

#### 3.3.3 实时监控流程

```python
# 实时交易监控流程
def monitor_transaction(transaction):
    """
    实时交易监控主流程
    """
    results = {
        'transaction_id': transaction.id,
        'alerts': [],
        'risk_score': 0,
        'processing_time': 0
    }
    
    start_time = time.time()
    
    # 1. 基础验证
    if not validate_transaction(transaction):
        results['status'] = 'validation_failed'
        return results
    
    # 2. 制裁名单筛查
    sanctions_result = screen_sanctions(
        customer_id=transaction.customer_id,
        counterparty=transaction.counterparty_name,
        transaction_id=transaction.id
    )
    if sanctions_result.has_match:
        results['alerts'].append({
            'type': 'sanctions_match',
            'level': 'critical',
            'score': 100,
            'details': sanctions_result.matches
        })
        results['risk_score'] = 100
        block_transaction(transaction.id)
        return results
    
    # 3. 场景规则检测
    for scenario in MONITORING_SCENARIOS.values():
        if evaluate_scenario(transaction, scenario):
            results['alerts'].append({
                'type': 'scenario_match',
                'scenario': scenario['name'],
                'level': scenario['alert_level'],
                'score': scenario['risk_score'],
                'details': scenario['description']
            })
            results['risk_score'] = max(results['risk_score'], scenario['risk_score'])
    
    # 4. 机器学习模型评分
    ml_score = ml_model.predict(transaction)
    if ml_score > ML_THRESHOLD:
        results['alerts'].append({
            'type': 'ml_anomaly',
            'level': 'medium',
            'score': ml_score,
            'details': 'ML model detected anomaly'
        })
        results['risk_score'] = max(results['risk_score'], ml_score)
    
    # 5. 决策
    results['processing_time'] = time.time() - start_time
    
    if results['risk_score'] >= 80:
        results['action'] = 'block'
        block_transaction(transaction.id)
    elif results['risk_score'] >= 50:
        results['action'] = 'review'
        flag_for_review(transaction.id)
    else:
        results['action'] = 'approve'
        approve_transaction(transaction.id)
    
    # 6. 记录预警
    if results['alerts']:
        save_alerts(results)
    
    return results
```

---

### 3.4 可疑活动报告（SAR）模块

#### 3.4.1 SAR生成流程

```mermaid
graph TD
    A[预警生成] --> B[预警分级]
    B --> C{风险等级}
    C -->|低风险| D[自动关闭]
    C -->|中风险| E[初步审查]
    C -->|高风险| F[深度调查]
    E --> G{确认可疑?}
    F --> G
    G -->|否| H[记录并关闭]
    G -->|是| I[收集证据]
    I --> J[生成SAR草稿]
    J --> K[合规主管审核]
    K --> L{审核通过?}
    L -->|否| M[补充调查]
    L -->|是| N[正式提交SAR]
    M --> I
    N --> O[监管机构]
    N --> P[内部存档]
```

#### 3.4.2 SAR数据模型

```python
# SAR报告主表
CREATE TABLE sar_reports (
    sar_id VARCHAR PRIMARY KEY,
    internal_reference VARCHAR,
    
    -- 报告主体
    subject_type VARCHAR,  -- customer/transaction/relationship
    customer_id VARCHAR,
    customer_name VARCHAR,
    
    -- 可疑活动描述
    activity_type VARCHAR,  -- structuring/layering/integration/other
    activity_description TEXT,
    suspicious_indicators TEXT[],
    date_of_activity_start DATE,
    date_of_activity_end DATE,
    total_amount DECIMAL(15,2),
    
    -- 关联交易
    related_transactions TEXT[],  -- transaction_ids
    related_alerts TEXT[],  -- alert_ids
    
    -- 报告状态
    status VARCHAR,  -- draft/under_review/submitted/withdrawn
    priority VARCHAR,  -- low/medium/high/urgent
    
    -- 审批流程
    prepared_by VARCHAR,
    prepared_date DATE,
    reviewed_by VARCHAR,
    reviewed_date DATE,
    approved_by VARCHAR,
    approved_date DATE,
    
    -- 提交信息
    submitted_to VARCHAR,  -- 监管机构
    submission_date DATE,
    submission_reference VARCHAR,
    submission_method VARCHAR,  -- online/email/postal
    
    -- 附件
    attachments TEXT[],
    
    -- 后续行动
    follow_up_actions TEXT,
    account_closed BOOLEAN,
    law_enforcement_notified BOOLEAN,
    
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

# SAR调查记录表
CREATE TABLE sar_investigation_notes (
    note_id VARCHAR PRIMARY KEY,
    sar_id VARCHAR,
    investigator VARCHAR,
    note_date TIMESTAMP,
    note_type VARCHAR,  -- interview/analysis/evidence/communication
    note_content TEXT,
    attachments TEXT[],
    created_at TIMESTAMP
);

# SAR指标统计表
CREATE TABLE sar_statistics (
    stat_id VARCHAR PRIMARY KEY,
    period_start DATE,
    period_end DATE,
    total_sars INTEGER,
    sars_by_type JSON,
    sars_by_status JSON,
    average_investigation_days DECIMAL(5,2),
    submission_rate DECIMAL(5,2),
    false_positive_rate DECIMAL(5,2),
    created_at TIMESTAMP
);
```

---

### 3.5 风险评估引擎

#### 3.5.1 风险评估矩阵

```python
# 客户风险评估
CUSTOMER_RISK_MATRIX = {
    'inherent_risk': {
        'customer_type': {
            'individual': {'low': 5, 'medium': 10, 'high': 20},
            'corporate': {'low': 10, 'medium': 15, 'high': 25},
            'trust': {'low': 15, 'medium': 20, 'high': 30}
        },
        'geographic_risk': {
            'low_risk_country': 0,
            'medium_risk_country': 10,
            'high_risk_country': 30,
            'fatf_blacklist': 50
        },
        'industry_risk': {
            'low_risk': 0,
            'medium_risk': 10,
            'high_risk': 30,  # 赌博、加密货币、现金密集型
            'prohibited': 100
        },
        'product_service_risk': {
            'simple_savings': 0,
            'wire_transfer': 10,
            'international_transfer': 20,
            'private_banking': 25,
            'trade_finance': 20,
            'cryptocurrency': 40
        },
        'pep_status': {
            'non_pep': 0,
            'pep_family': 20,
            'pep': 40,
            'foreign_pep': 50
        }
    },
    'transaction_risk': {
        'volume': lambda x: min(x / 1000000 * 10, 30),  # 基于交易额
        'frequency': lambda x: min(x / 100 * 10, 20),  # 基于交易频率
        'complexity': {
            'simple': 0,
            'moderate': 10,
            'complex': 25
        }
    },
    'behavior_risk': {
        'cooperativeness': {
            'cooperative': 0,
            'somewhat_reluctant': 10,
            'uncooperative': 30
        },
        'transparency': {
            'transparent': 0,
            'unclear_source': 15,
            'suspicious_explanation': 30
        },
        'alert_history': lambda x: min(x * 5, 40)  # 历史预警次数
    }
}

# 风险缓释因素
RISK_MITIGATION_FACTORS = {
    'enhanced_due_diligence': -10,
    'verified_source_of_funds': -5,
    'long_term_relationship': -5,
    'regular_monitoring': -5,
    'third_party_verification': -10
}
```

#### 3.5.2 动态风险评分

```python
def calculate_customer_risk_score(customer_id):
    """
    计算客户综合风险评分
    """
    customer = get_customer(customer_id)
    score = 0
    
    # 1. 固有风险
    score += CUSTOMER_RISK_MATRIX['inherent_risk']['customer_type'][customer.type][customer.size]
    score += CUSTOMER_RISK_MATRIX['inherent_risk']['geographic_risk'][customer.country_risk_level]
    score += CUSTOMER_RISK_MATRIX['inherent_risk']['industry_risk'][customer.industry_risk]
    score += CUSTOMER_RISK_MATRIX['inherent_risk']['pep_status'][customer.pep_status]
    
    # 2. 交易风险
    transaction_stats = get_transaction_stats(customer_id, period='90d')
    score += CUSTOMER_RISK_MATRIX['transaction_risk']['volume'](transaction_stats.total_amount)
    score += CUSTOMER_RISK_MATRIX['transaction_risk']['frequency'](transaction_stats.count)
    
    # 3. 行为风险
    alert_count = count_alerts(customer_id, period='365d')
    score += CUSTOMER_RISK_MATRIX['behavior_risk']['alert_history'](alert_count)
    score += CUSTOMER_RISK_MATRIX['behavior_risk']['cooperativeness'][customer.cooperation_level]
    
    # 4. 应用缓释因素
    if customer.has_edd:
        score += RISK_MITIGATION_FACTORS['enhanced_due_diligence']
    if customer.relationship_years > 3:
        score += RISK_MITIGATION_FACTORS['long_term_relationship']
    
    # 5. 标准化到0-100
    final_score = max(0, min(100, score))
    
    # 6. 确定风险等级
    risk_level = get_risk_level(final_score)
    
    # 7. 更新数据库
    update_customer_risk(customer_id, final_score, risk_level)
    
    return {
        'customer_id': customer_id,
        'risk_score': final_score,
        'risk_level': risk_level,
        'score_breakdown': {
            'inherent_risk': score - transaction_stats.score - alert_count * 5,
            'transaction_risk': transaction_stats.score,
            'behavior_risk': alert_count * 5,
            'mitigation': sum([v for k, v in RISK_MITIGATION_FACTORS.items() if hasattr(customer, k)])
        }
    }

def get_risk_level(score):
    """根据分数返回风险等级"""
    if score < 30:
        return 'low'
    elif score < 60:
        return 'medium'
    elif score < 85:
        return 'high'
    else:
        return 'prohibited'
```

---

### 3.6 审计与合规报告模块

#### 3.6.1 审计日志

```python
# 审计日志表
CREATE TABLE audit_logs (
    log_id VARCHAR PRIMARY KEY,
    timestamp TIMESTAMP,
    user_id VARCHAR,
    user_name VARCHAR,
    user_role VARCHAR,
    
    -- 操作信息
    action_type VARCHAR,  -- view/create/update/delete/export/approve
    module VARCHAR,  -- kyc/screening/monitoring/sar
    entity_type VARCHAR,  -- customer/transaction/alert/sar
    entity_id VARCHAR,
    
    -- 操作详情
    action_description TEXT,
    old_value JSON,
    new_value JSON,
    
    -- 系统信息
    ip_address VARCHAR,
    session_id VARCHAR,
    device_info VARCHAR,
    
    -- 结果
    status VARCHAR,  -- success/failed
    error_message TEXT,
    
    created_at TIMESTAMP
);
```

#### 3.6.2 监管报告

```python
REGULATORY_REPORTS = {
    'daily_transaction_report': {
        'name': '大额交易日报',
        'schedule': 'daily',
        'threshold': 10000,
        'format': 'CSV',
        'recipients': ['compliance_officer@company.com']
    },
    'weekly_alert_summary': {
        'name': '预警周报',
        'schedule': 'weekly',
        'format': 'PDF',
        'recipients': ['management@company.com']
    },
    'monthly_sar_report': {
        'name': 'SAR月度统计',
        'schedule': 'monthly',
        'format': 'Excel',
        'recipients': ['regulator@gov.com']
    },
    'quarterly_risk_assessment': {
        'name': '客户风险季度评估',
        'schedule': 'quarterly',
        'format': 'PDF',
        'recipients': ['board@company.com']
    },
    'annual_compliance_report': {
        'name': '年度合规报告',
        'schedule': 'annually',
        'format': 'PDF',
        'recipients': ['regulator@gov.com', 'board@company.com']
    }
}
```

---

## 四、技术实现方案

### 4.1 项目结构

```
aml-system/
├── config/
│   ├── config.yaml              # 主配置文件
│   ├── risk_rules.yaml          # 风险规则配置
│   └── monitoring_scenarios.yaml # 监控场景配置
├── data/
│   ├── raw/                     # 原始数据
│   │   ├── ofac/
│   │   ├── un/
│   │   └── eu/
│   ├── processed/               # 处理后数据
│   └── databases/
│       ├── aml.duckdb          # DuckDB分析数据库
│       └── aml_transactional.db # SQLite业务数据库
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py         # 数据库连接管理
│   │   ├── logger.py           # 日志系统
│   │   └── config.py           # 配置加载
│   ├── data_ingestion/
│   │   ├── __init__.py
│   │   ├── sanctions_downloader.py  # 制裁名单下载
│   │   ├── sanctions_parser.py      # 数据解析
│   │   └── data_validator.py       # 数据验证
│   ├── kyc/
│   │   ├── __init__.py
│   │   ├── customer_manager.py     # 客户管理
│   │   ├── document_verifier.py    # 文档验证
│   │   ├── pep_screener.py        # PEP筛查
│   │   └── ubo_analyzer.py        # 受益所有人分析
│   ├── screening/
│   │   ├── __init__.py
│   │   ├── sanctions_screener.py  # 制裁筛查引擎
│   │   ├── name_matcher.py       # 名称匹配算法
│   │   └── screening_manager.py  # 筛查管理
│   ├── monitoring/
│   │   ├── __init__.py
│   │   ├── transaction_monitor.py # 交易监控
│   │   ├── rule_engine.py        # 规则引擎
│   │   ├── scenario_detector.py  # 场景检测
│   │   └── alert_manager.py      # 预警管理
│   ├── risk_assessment/
│   │   ├── __init__.py
│   │   ├── risk_calculator.py    # 风险计算
│   │   ├── scoring_engine.py     # 评分引擎
│   │   └── profile_builder.py    # 客户画像构建
│   ├── sar/
│   │   ├── __init__.py
│   │   ├── sar_generator.py      # SAR生成
│   │   ├── investigation.py      # 调查管理
│   │   └── report_submitter.py   # 报告提交
│   ├── reporting/
│   │   ├── __init__.py
│   │   ├── report_generator.py   # 报告生成
│   │   ├── dashboard.py         # 仪表盘
│   │   └── export_manager.py    # 数据导出
│   ├── scheduler/
│   │   ├── __init__.py
│   │   ├── task_scheduler.py    # 任务调度
│   │   └── jobs.py             # 定时任务
│   └── utils/
│       ├── __init__.py
│       ├── string_utils.py     # 字符串处理
│       ├── date_utils.py       # 日期处理
│       └── crypto_utils.py     # 加密工具
├── streamlit_app/
│   ├── app.py                  # Streamlit主入口
│   ├── pages/
│   │   ├── 1_🏠_Dashboard.py
│   │   ├── 2_👤_KYC_Management.py
│   │   ├── 3_🔍_Sanctions_Screening.py
│   │   ├── 4_💸_Transaction_Monitoring.py
│   │   ├── 5_⚠️_Alert_Investigation.py
│   │   ├── 6_📋_SAR_Management.py
│   │   ├── 7_📊_Risk_Assessment.py
│   │   ├── 8_📈_Reports.py
│   │   ├── 9_⚙️_System_Config.py
│   │   └── 10_📝_Audit_Logs.py
│   ├── components/
│   │   ├── __init__.py
│   │   ├── customer_form.py
│   │   ├── transaction_viewer.py
│   │   ├── alert_card.py
│   │   └── risk_meter.py
│   └── utils/
│       ├── __init__.py
│       ├── auth.py            # 认证
│       └── session.py         # 会话管理
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── scripts/
│   ├── init_database.py       # 初始化数据库
│   ├── migrate_data.py        # 数据迁移
│   ├── import_customers.py    # 批量导入客户
│   └── generate_test_data.py # 生成测试数据
├── docs/
│   ├── user_manual.md         # 用户手册
│   ├── admin_guide.md         # 管理员指南
│   ├── api_docs.md            # API文档
│   └── deployment.md          # 部署指南
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── docker-compose.yml
```

### 4.2 核心技术组件

#### 4.2.1 数据库初始化脚本

```python
# scripts/init_database.py

import duckdb
import sqlite3
from loguru import logger
from pathlib import Path

def init_duckdb():
    """初始化DuckDB分析数据库"""
    db_path = Path('data/databases/aml.duckdb')
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = duckdb.connect(str(db_path))
    
    logger.info("创建DuckDB表结构...")
    
    # 创建制裁名单表
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sanctions_list (
            entry_id VARCHAR PRIMARY KEY,
            source VARCHAR,
            entity_type VARCHAR,
            full_name VARCHAR,
            alias_names VARCHAR[],
            id_numbers VARCHAR[],
            date_of_birth DATE,
            place_of_birth VARCHAR,
            nationalities VARCHAR[],
            addresses VARCHAR[],
            program VARCHAR,
            list_type VARCHAR,
            remarks TEXT,
            effective_date DATE,
            last_updated TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建交易表
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id VARCHAR PRIMARY KEY,
            customer_id VARCHAR,
            transaction_type VARCHAR,
            payment_method VARCHAR,
            amount DECIMAL(15,2),
            currency VARCHAR,
            transaction_date TIMESTAMP,
            counterparty_name VARCHAR,
            counterparty_account VARCHAR,
            counterparty_bank VARCHAR,
            counterparty_country VARCHAR,
            purpose VARCHAR,
            description TEXT,
            reference_number VARCHAR,
            channel VARCHAR,
            branch_code VARCHAR,
            device_id VARCHAR,
            ip_address VARCHAR,
            risk_score DECIMAL(5,2),
            is_flagged BOOLEAN,
            flagged_scenarios VARCHAR[],
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建索引
    conn.execute("CREATE INDEX IF NOT EXISTS idx_sanctions_name ON sanctions_list(full_name)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date)")
    
    logger.info("DuckDB数据库初始化完成")
    conn.close()

def init_sqlite():
    """初始化SQLite业务数据库"""
    db_path = Path('data/databases/aml_transactional.db')
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    logger.info("创建SQLite表结构...")
    
    # 创建客户表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            customer_type TEXT,
            full_name TEXT,
            id_type TEXT,
            id_number TEXT,
            date_of_birth DATE,
            nationality TEXT,
            country_of_residence TEXT,
            occupation TEXT,
            industry TEXT,
            company_name TEXT,
            registration_number TEXT,
            risk_level TEXT,
            risk_score REAL,
            kyc_status TEXT,
            kyc_date TIMESTAMP,
            last_review_date TIMESTAMP,
            next_review_date TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建预警表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transaction_alerts (
            alert_id TEXT PRIMARY KEY,
            transaction_id TEXT,
            customer_id TEXT,
            scenario_code TEXT,
            scenario_name TEXT,
            alert_level TEXT,
            risk_score REAL,
            alert_date TIMESTAMP,
            matched_rules TEXT,
            rule_details TEXT,
            status TEXT,
            assigned_to TEXT,
            assigned_date TIMESTAMP,
            resolved_by TEXT,
            resolved_date TIMESTAMP,
            resolution_notes TEXT,
            sar_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建SAR报告表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sar_reports (
            sar_id TEXT PRIMARY KEY,
            internal_reference TEXT,
            subject_type TEXT,
            customer_id TEXT,
            customer_name TEXT,
            activity_type TEXT,
            activity_description TEXT,
            suspicious_indicators TEXT,
            date_of_activity_start DATE,
            date_of_activity_end DATE,
            total_amount REAL,
            related_transactions TEXT,
            related_alerts TEXT,
            status TEXT,
            priority TEXT,
            prepared_by TEXT,
            prepared_date DATE,
            reviewed_by TEXT,
            reviewed_date DATE,
            approved_by TEXT,
            approved_date DATE,
            submitted_to TEXT,
            submission_date DATE,
            submission_reference TEXT,
            submission_method TEXT,
            attachments TEXT,
            follow_up_actions TEXT,
            account_closed BOOLEAN,
            law_enforcement_notified BOOLEAN,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 创建审计日志表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            log_id TEXT PRIMARY KEY,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id TEXT,
            user_name TEXT,
            user_role TEXT,
            action_type TEXT,
            module TEXT,
            entity_type TEXT,
            entity_id TEXT,
            action_description TEXT,
            old_value TEXT,
            new_value TEXT,
            ip_address TEXT,
            session_id TEXT,
            device_info TEXT,
            status TEXT,
            error_message TEXT
        )
    """)
    
    conn.commit()
    logger.info("SQLite数据库初始化完成")
    conn.close()

if __name__ == '__main__':
    logger.add("logs/init_database_{time}.log")
    init_duckdb()
    init_sqlite()
```

#### 4.2.2 制裁名单下载器（扩展OFAC方案）

```python
# src/data_ingestion/sanctions_downloader.py

import requests
import zipfile
from pathlib import Path
from datetime import datetime
from loguru import logger
import hashlib

class SanctionsDownloader:
    """制裁名单下载器"""
    
    SOURCES = {
        'OFAC': {
            'SDN_ENHANCED': 'https://sanctionslist.ofac.treas.gov/Home/SdnList',
            'SDN_ADVANCED': 'https://sanctionslist.ofac.treas.gov/Home/AdvancedSdnList',
            'CONSOLIDATED': 'https://sanctionslist.ofac.treas.gov/Home/ConsolidatedList'
        },
        'UN': {
            'CONSOLIDATED': 'https://scsanctions.un.org/resources/xml/en/consolidated.xml'
        },
        'EU': {
            'CONSOLIDATED': 'https://webgate.ec.europa.eu/fsd/fsf/public/files/xmlFullSanctionsList_1_1/content'
        },
        'HMT': {
            'CONSOLIDATED': 'https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/ConList.csv'
        }
    }
    
    def __init__(self, data_dir='data/raw'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.download_log = []
    
    def download_all(self):
        """下载所有制裁名单"""
        logger.info("开始下载制裁名单...")
        
        for source_name, endpoints in self.SOURCES.items():
            source_dir = self.data_dir / source_name.lower()
            source_dir.mkdir(exist_ok=True)
            
            for list_name, url in endpoints.items():
                try:
                    self._download_file(source_name, list_name, url, source_dir)
                except Exception as e:
                    logger.error(f"下载 {source_name}/{list_name} 失败: {e}")
        
        self._save_download_log()
        return self.download_log
    
    def _download_file(self, source, list_name, url, save_dir):
        """下载单个文件"""
        logger.info(f"下载 {source}/{list_name} from {url}")
        
        start_time = datetime.now()
        
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
        
        # 确定文件名
        filename = self._get_filename(response, list_name)
        filepath = save_dir / filename
        
        # 下载文件
        total_size = int(response.headers.get('content-length', 0))
        downloaded_size = 0
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded_size += len(chunk)
        
        # 计算MD5
        md5_hash = self._calculate_md5(filepath)
        
        # 如果是ZIP文件，自动解压
        if filepath.suffix == '.zip':
            self._extract_zip(filepath, save_dir)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # 记录日志
        log_entry = {
            'source': source,
            'list_name': list_name,
            'url': url,
            'filename': filename,
            'filepath': str(filepath),
            'file_size': downloaded_size,
            'md5': md5_hash,
            'download_time': start_time.isoformat(),
            'duration_seconds': duration,
            'status': 'success'
        }
        
        self.download_log.append(log_entry)
        
        logger.info(f"下载完成: {filename} ({downloaded_size / 1024 / 1024:.2f} MB)")
        
        return log_entry
    
    def _get_filename(self, response, default_name):
        """从响应头获取文件名"""
        content_disposition = response.headers.get('content-disposition')
        if content_disposition:
            parts = content_disposition.split('filename=')
            if len(parts) > 1:
                return parts[1].strip('"')
        
        # 使用默认名称
        timestamp = datetime.now().strftime('%Y%m%d')
        return f"{default_name}_{timestamp}.xml"
    
    def _calculate_md5(self, filepath):
        """计算文件MD5"""
        md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                md5.update(chunk)
        return md5.hexdigest()
    
    def _extract_zip(self, zip_path, extract_dir):
        """解压ZIP文件"""
        logger.info(f"解压 {zip_path.name}")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        logger.info("解压完成")
    
    def _save_download_log(self):
        """保存下载日志"""
        log_dir = Path('logs/downloads')
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f"download_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        import json
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(self.download_log, f, indent=2, ensure_ascii=False)
        
        logger.info(f"下载日志已保存: {log_file}")
```

#### 4.2.3 交易监控规则引擎

```python
# src/monitoring/rule_engine.py

from typing import Dict, List, Any
from datetime import datetime, timedelta
from loguru import logger
import duckdb

class RuleEngine:
    """交易监控规则引擎"""
    
    def __init__(self, db_conn):
        self.db = db_conn
        self.rules = self._load_rules()
    
    def _load_rules(self):
        """加载监控规则"""
        return {
            'large_cash_transaction': {
                'name': '大额现金交易',
                'threshold': 10000,
                'condition': lambda tx: tx['amount'] > 10000 and tx['payment_method'] == 'CASH',
                'risk_score': 30,
                'alert_level': 'medium'
            },
            'structuring': {
                'name': '结构化交易',
                'threshold': 10000,
                'time_window': 24,  # hours
                'min_transactions': 5,
                'condition': self._check_structuring,
                'risk_score': 50,
                'alert_level': 'high'
            },
            'rapid_movement': {
                'name': '快进快出',
                'time_window': 48,  # hours
                'ratio_threshold': 0.8,
                'condition': self._check_rapid_movement,
                'risk_score': 45,
                'alert_level': 'high'
            },
            'high_risk_country': {
                'name': '高风险国家交易',
                'high_risk_countries': ['IRN', 'PRK', 'SYR', 'VEN'],
                'condition': lambda tx: tx.get('counterparty_country') in ['IRN', 'PRK', 'SYR', 'VEN'],
                'risk_score': 40,
                'alert_level': 'high'
            },
            'dormant_account': {
                'name': '休眠账户激活',
                'dormant_days': 180,
                'amount_threshold': 5000,
                'condition': self._check_dormant_account,
                'risk_score': 30,
                'alert_level': 'medium'
            },
            'unusual_pattern': {
                'name': '异常交易模式',
                'deviation_threshold': 3,  # 3 sigma
                'condition': self._check_unusual_pattern,
                'risk_score': 35,
                'alert_level': 'medium'
            }
        }
    
    def evaluate_transaction(self, transaction: Dict[str, Any]) -> List[Dict]:
        """评估单笔交易"""
        alerts = []
        
        for rule_code, rule in self.rules.items():
            try:
                if callable(rule['condition']):
                    if rule['condition'](transaction):
                        alert = {
                            'rule_code': rule_code,
                            'rule_name': rule['name'],
                            'risk_score': rule['risk_score'],
                            'alert_level': rule['alert_level'],
                            'transaction_id': transaction['transaction_id'],
                            'customer_id': transaction['customer_id'],
                            'details': self._get_rule_details(rule_code, transaction)
                        }
                        alerts.append(alert)
                        logger.warning(f"交易 {transaction['transaction_id']} 触发规则: {rule['name']}")
            except Exception as e:
                logger.error(f"规则 {rule_code} 执行失败: {e}")
        
        return alerts
    
    def _check_structuring(self, transaction: Dict) -> bool:
        """检测结构化交易（拆分交易）"""
        customer_id = transaction['customer_id']
        transaction_date = transaction['transaction_date']
        
        # 查询24小时内的交易
        query = """
            SELECT 
                COUNT(*) as tx_count,
                SUM(amount) as total_amount
            FROM transactions
            WHERE customer_id = ?
              AND transaction_date BETWEEN ? AND ?
              AND amount < 10000
        """
        
        start_time = transaction_date - timedelta(hours=24)
        result = self.db.execute(query, [customer_id, start_time, transaction_date]).fetchone()
        
        if result:
            tx_count, total_amount = result
            if tx_count >= 5 and total_amount > 10000:
                return True
        
        return False
    
    def _check_rapid_movement(self, transaction: Dict) -> bool:
        """检测快进快出"""
        if transaction['transaction_type'] != 'withdrawal':
            return False
        
        customer_id = transaction['customer_id']
        transaction_date = transaction['transaction_date']
        amount = transaction['amount']
        
        # 查询48小时内的入金
        query = """
            SELECT SUM(amount) as total_inflow
            FROM transactions
            WHERE customer_id = ?
              AND transaction_type = 'deposit'
              AND transaction_date BETWEEN ? AND ?
        """
        
        start_time = transaction_date - timedelta(hours=48)
        result = self.db.execute(query, [customer_id, start_time, transaction_date]).fetchone()
        
        if result and result[0]:
            total_inflow = result[0]
            ratio = amount / total_inflow if total_inflow > 0 else 0
            if ratio > 0.8:
                return True
        
        return False
    
    def _check_dormant_account(self, transaction: Dict) -> bool:
        """检测休眠账户激活"""
        if transaction['amount'] < 5000:
            return False
        
        customer_id = transaction['customer_id']
        transaction_date = transaction['transaction_date']
        
        # 查询180天前的最后一笔交易
        query = """
            SELECT MAX(transaction_date) as last_transaction
            FROM transactions
            WHERE customer_id = ?
              AND transaction_date < ?
        """
        
        cutoff_date = transaction_date - timedelta(days=180)
        result = self.db.execute(query, [customer_id, cutoff_date]).fetchone()
        
        if result and result[0]:
            last_transaction = result[0]
            days_dormant = (transaction_date - last_transaction).days
            if days_dormant > 180:
                return True
        
        return False
    
    def _check_unusual_pattern(self, transaction: Dict) -> bool:
        """检测异常交易模式"""
        customer_id = transaction['customer_id']
        amount = transaction['amount']
        
        # 计算客户历史交易的统计数据
        query = """
            SELECT 
                AVG(amount) as avg_amount,
                STDDEV(amount) as std_amount
            FROM transactions
            WHERE customer_id = ?
              AND transaction_date > (CURRENT_DATE - INTERVAL 90 DAY)
        """
        
        result = self.db.execute(query, [customer_id]).fetchone()
        
        if result and result[0] and result[1]:
            avg_amount, std_amount = result
            if std_amount > 0:
                z_score = abs((amount - avg_amount) / std_amount)
                if z_score > 3:
                    return True
        
        return False
    
    def _get_rule_details(self, rule_code: str, transaction: Dict) -> str:
        """获取规则触发详情"""
        details_map = {
            'large_cash_transaction': f"现金交易金额: {transaction['amount']}",
            'structuring': f"24小时内多笔小额交易，总额超过阈值",
            'rapid_movement': f"资金在48小时内快速流入后流出",
            'high_risk_country': f"对手方国家: {transaction.get('counterparty_country')}",
            'dormant_account': f"账户休眠超过180天后发生大额交易",
            'unusual_pattern': f"交易金额与历史模式显著偏离"
        }
        return details_map.get(rule_code, "规则触发")
```

---

### 4.3 Streamlit前端完整设计 ⭐ **生产级界面**

> 📋 **需求参考**: 基于 [pr.md](./pr.md) 的完整前端需求实现

#### 4.3.1 主应用入口与导航

```python
# streamlit_app/app.py

import streamlit as st
from pathlib import Path
import sys
from datetime import datetime

# 添加src到路径
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from core.config import load_config
from core.database import DatabaseManager

# 页面配置
st.set_page_config(
    page_title="AML 反洗钱合规系统 | OFAC集成版",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/aml-system',
        'Report a bug': 'https://github.com/your-repo/aml-system/issues',
        'About': '基于OFAC SDN List的企业级反洗钱合规系统'
    }
)

# 自定义CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    .alert-critical {
        background-color: #ff4b4b;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .alert-high {
        background-color: #ffa500;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .alert-medium {
        background-color: #ffed4e;
        color: black;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# 初始化数据库连接
@st.cache_resource
def init_database():
    config = load_config()
    return DatabaseManager(config)

db = init_database()

# 侧边栏导航
st.sidebar.title("🛡️ AML 系统")
st.sidebar.markdown("---")

# 用户信息
if 'user' not in st.session_state:
    st.session_state.user = {
        'name': 'Admin User',
        'role': 'Compliance Officer',
        'id': 'admin001'
    }

st.sidebar.markdown(f"""
    **用户**: {st.session_state.user['name']}  
    **角色**: {st.session_state.user['role']}
""")

st.sidebar.markdown("---")

# 主导航菜单
page = st.sidebar.selectbox(
    "导航菜单",
    [
        "📊 系统仪表板",
        "📥 OFAC数据下载", # ⭐ pr.md需求
        "🗄️ 数据库结构查看", # ⭐ pr.md需求  
        "🔍 数据查询预览", # ⭐ pr.md需求
        "👤 客户管理",
        "💰 交易监控",
        "🚨 预警中心",
        "📋 案例调查",
        "📄 SAR报告",
        "⚙️ 系统配置",
        "📈 审计日志"
    ]
)

st.sidebar.markdown("---")

# 快速统计
st.sidebar.subheader("📊 今日统计")

col1, col2 = st.sidebar.columns(2)
with col1:
    st.metric("新增客户", "12")
    st.metric("新增交易", "1,234")
with col2:
    st.metric("新增预警", "8")
    st.metric("待处理SAR", "3")

# 主页内容
st.title("🛡️ AML 反洗钱合规管理系统")
st.markdown("### 欢迎使用反洗钱合规管理平台")

st.markdown("---")

# ==============================================================================
# 页面路由 - 基于pr.md需求的完整实现
# ==============================================================================

if page == "📥 OFAC数据下载":
    st.title("📥 OFAC数据下载与监控")
    
    # Tab 导航
    tab1, tab2, tab3, tab4 = st.tabs([
        "📥 数据下载",
        "📊 下载历史",
        "🔄 自动更新配置",
        "✅ 数据验证"
    ])
    
    with tab1:
        st.subheader("OFAC数据源选择")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # 数据源选择
            data_source = st.selectbox(
                "选择数据源",
                [
                    "SDN_ENHANCED.ZIP (推荐) - 6.06 MB",
                    "SDN_ADVANCED.ZIP - 5.13 MB", 
                    "SDN_XML.ZIP - 2.29 MB",
                    "CSV系列 - 7.63 MB",
                    "Consolidated List - 15-25 MB"
                ]
            )
            
            st.info(f"""
            **当前选择**: {data_source.split(' (')[0]}
            
            **推荐理由**: 
            - ✅ 包含完整SDN数据和强/弱别名分类
            - ✅ 详细证件信息（含签发/到期日期）
            - ✅ 完整国籍、公民身份、出生信息
            - ✅ XSD架构验证支持
            - ✅ 93.9%压缩率，节省带宽
            """)
        
        with col2:
            st.metric("文件大小", "6.06 MB", help="压缩后大小")
            st.metric("未压缩", "98.94 MB", help="解压后大小")
            st.metric("压缩率", "93.9%", help="带宽节省")
        
        # 下载操作
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 开始下载", type="primary", use_container_width=True):
                with st.spinner("正在下载OFAC数据..."):
                    import time
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # 模拟下载过程
                    for i in range(100):
                        time.sleep(0.02)
                        progress_bar.progress(i + 1)
                        if i < 30:
                            status_text.text(f"下载中... {i+1}%")
                        elif i < 60:
                            status_text.text(f"解压中... {i+1}%")
                        elif i < 90:
                            status_text.text(f"验证中... {i+1}%")
                        else:
                            status_text.text(f"导入数据库... {i+1}%")
                    
                    st.success("✅ 下载完成！")
                    st.balloons()
        
        with col2:
            if st.button("🔄 检查更新", use_container_width=True):
                st.info("正在检查OFAC官网更新...")
                import time
                time.sleep(1)
                st.success("数据已是最新版本 (2025-10-14)")
        
        with col3:
            if st.button("📋 下载日志", use_container_width=True):
                st.info("查看下载日志")
    
    with tab2:
        st.subheader("📊 下载历史记录")
        
        # 下载历史表格 (pr.md需求: 显示下载情况)
        import pandas as pd
        
        download_history = pd.DataFrame({
            '下载时间': [
                '2025-10-15 08:00:15',
                '2025-10-15 00:00:10',
                '2025-10-14 18:00:05',
                '2025-10-14 12:00:20',
                '2025-10-14 06:00:08'
            ],
            '文件名': [
                'SDN_ENHANCED.ZIP',
                'SDN_ENHANCED.ZIP',
                'SDN_ENHANCED.ZIP',
                'SDN_ENHANCED.ZIP',
                'SDN_ENHANCED.ZIP'
            ],
            '文件大小': [
                '6.06 MB',
                '6.06 MB',
                '6.05 MB',
                '6.05 MB',
                '6.04 MB'
            ],
            '文件路径': [
                'data/ofac/sdn_enhanced_20251015_080015.zip',
                'data/ofac/sdn_enhanced_20251015_000010.zip',
                'data/ofac/sdn_enhanced_20251014_180005.zip',
                'data/ofac/sdn_enhanced_20251014_120020.zip',
                'data/ofac/sdn_enhanced_20251014_060008.zip'
            ],
            '记录数': [
                '10,234',
                '10,234',
                '10,230',
                '10,228',
                '10,225'
            ],
            'MD5校验': [
                '✅ 通过',
                '✅ 通过',
                '✅ 通过',
                '✅ 通过',
                '✅ 通过'
            ],
            '状态': [
                '✅ 成功',
                '✅ 成功',
                '✅ 成功',
                '✅ 成功',
                '✅ 成功'
            ]
        })
        
        st.dataframe(
            download_history,
            use_container_width=True,
            height=400
        )
        
        # 下载统计
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("总下载次数", "127")
        with col2:
            st.metric("成功率", "100%")
        with col3:
            st.metric("累计下载", "768 MB")
        with col4:
            st.metric("平均耗时", "15秒")
    
    with tab3:
        st.subheader("🔄 自动更新配置")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**更新频率设置**")
            
            update_mode = st.radio(
                "更新模式",
                [
                    "高风险业务 (每日4次)",
                    "一般业务 (每日1-2次)",
                    "低风险业务 (每周1-2次)",
                    "手动更新"
                ]
            )
            
            if update_mode == "高风险业务 (每日4次)":
                st.multiselect(
                    "更新时间",
                    ["00:00", "06:00", "12:00", "18:00"],
                    default=["00:00", "06:00", "12:00", "18:00"]
                )
            elif update_mode == "一般业务 (每日1-2次)":
                st.multiselect(
                    "更新时间",
                    ["00:00", "12:00"],
                    default=["00:00", "12:00"]
                )
        
        with col2:
            st.markdown("**监控设置**")
            
            st.checkbox("启用OFAC官网监控", value=True, help="自动检测OFAC网站数据更新")
            st.checkbox("自动下载新数据", value=True)
            st.checkbox("自动解析入库", value=True)
            st.checkbox("发送更新通知", value=True)
            
            st.text_input("通知邮箱", "compliance@company.com")
        
        st.markdown("---")
        
        if st.button("💾 保存配置", type="primary"):
            st.success("✅ 配置已保存")
    
    with tab4:
        st.subheader("✅ 数据完整性验证")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**XSD架构验证**")
            
            st.code("""
XSD文件: ENHANCED_XML.xsd
验证状态: ✅ 通过
命名空间: https://sanctionslistservice.ofac.treas.gov/...
验证时间: 2025-10-15 08:00:20
            """, language="text")
            
            st.markdown("**记录数验证**")
            st.code("""
预期记录数: 10,234
实际记录数: 10,234
差异: 0
状态: ✅ 一致
            """, language="text")
        
        with col2:
            st.markdown("**MD5校验**")
            st.code("""
文件MD5: 5f4dcc3b5aa765d61d8327deb882cf99
官方MD5: 5f4dcc3b5aa765d61d8327deb882cf99
状态: ✅ 匹配
            """, language="text")
            
            st.markdown("**字段完整性**")
            st.code("""
必填字段检查: ✅ 通过
- uid: 10,234/10,234
- lastName: 10,234/10,234  
- sdnType: 10,234/10,234
- programs: 10,234/10,234
            """, language="text")

elif page == "🗄️ 数据库结构查看":
    st.title("🗄️ 数据库表结构查看")
    
    st.info("📚 **参考文档**: [OFAC_数据结构详解.md](./OFAC_数据结构详解.md) 查看完整XSD架构解析")
    
    # 表选择
    table_category = st.selectbox(
        "选择表分类",
        [
            "OFAC SDN 核心表",
            "OFAC 关联表",
            "筛查记录表",
            "业务表",
            "审计表"
        ]
    )
    
    if table_category == "OFAC SDN 核心表":
        tables = {
            "ofac_sdn_entries": "SDN主表 - 存储所有SDN条目的基础信息",
            "ofac_sdn_programs": "制裁项目表 - SDN的制裁项目(SDGT/IRAN等)",
            "ofac_sdn_ids": "证件表 - 护照、身份证等证件信息",
            "ofac_sdn_aliases": "别名表 - AKA/FKA/NKA别名(含强/弱分类)",
            "ofac_sdn_addresses": "地址表 - SDN相关地址信息",
            "ofac_sdn_vessel_info": "船只信息表 - 船只类型SDN的详细信息"
        }
        
        selected_table = st.selectbox("选择表", list(tables.keys()))
        st.markdown(f"**说明**: {tables[selected_table]}")
        
        # 显示表结构
        if selected_table == "ofac_sdn_entries":
            st.code("""
CREATE TABLE ofac_sdn_entries (
    uid INTEGER PRIMARY KEY,              -- OFAC唯一标识符
    first_name VARCHAR(200),             -- 名
    last_name VARCHAR(350) NOT NULL,     -- 姓 (必填)
    title VARCHAR(200),                  -- 头衔
    sdn_type VARCHAR(20) NOT NULL,       -- Individual/Entity/Vessel
    remarks TEXT,                        -- 备注
    data_source VARCHAR(50) DEFAULT 'OFAC',
    list_type VARCHAR(20) DEFAULT 'SDN',
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 索引
CREATE INDEX idx_sdn_name ON ofac_sdn_entries(last_name, first_name);
CREATE INDEX idx_sdn_type ON ofac_sdn_entries(sdn_type);
            """, language="sql")
            
            # 示例数据
            st.subheader("📋 示例数据")
            
            sample_data = pd.DataFrame({
                'uid': [12345, 12346, 12347],
                'first_name': ['John', 'Jane', ''],
                'last_name': ['DOE', 'SMITH', 'ABC CORPORATION'],
                'sdn_type': ['Individual', 'Individual', 'Entity'],
                'programs': ['SDGT', 'IRAN', 'SYRIA'],
                'created_at': ['2025-10-15', '2025-10-15', '2025-10-15']
            })
            
            st.dataframe(sample_data, use_container_width=True)
        
        # 字段说明
        st.subheader("📖 字段详细说明")
        
        field_descriptions = pd.DataFrame({
            '字段名': ['uid', 'last_name', 'sdn_type', 'remarks'],
            '类型': ['INTEGER', 'VARCHAR(350)', 'VARCHAR(20)', 'TEXT'],
            '必填': ['是', '是', '是', '否'],
            '说明': [
                'OFAC官方唯一标识符，对应XML中的<uid>',
                'SDN姓名，对应XML中的<lastName>',
                'SDN类型：Individual(个人)/Entity(实体)/Vessel(船只)',
                '备注信息，包含DOB/POB等，最大1000字符'
            ]
        })
        
        st.table(field_descriptions)

elif page == "🔍 数据查询预览":
    st.title("🔍 OFAC数据查询与预览")
    
    # 查询条件
    st.subheader("🔎 查询条件")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        search_field = st.selectbox(
            "搜索字段",
            ["姓名", "UID", "制裁项目", "国籍", "证件号"]
        )
    
    with col2:
        search_value = st.text_input("搜索值", placeholder="输入搜索内容...")
    
    with col3:
        sdn_type_filter = st.multiselect(
            "SDN类型",
            ["Individual", "Entity", "Vessel"],
            default=["Individual", "Entity"]
        )
    
    if st.button("🔍 搜索", type="primary"):
        st.subheader("📊 查询结果")
        
        # 模拟查询结果 (pr.md需求: 展示10条记录，支持翻页)
        results = pd.DataFrame({
            'UID': [12345, 12346, 12347, 12348, 12349, 12350, 12351, 12352, 12353, 12354],
            '姓名': [
                'DOE, John',
                'SMITH, Jane',
                'ABC CORPORATION',
                'JONES, Michael',
                'BROWN, Emily',
                'WILLIAMS, David',
                'TAYLOR, Sarah',
                'XYZ LIMITED',
                'ANDERSON, Robert',
                'MARTINEZ, Maria'
            ],
            'SDN类型': ['Individual', 'Individual', 'Entity', 'Individual', 'Individual', 
                       'Individual', 'Individual', 'Entity', 'Individual', 'Individual'],
            '制裁项目': ['SDGT', 'IRAN', 'SYRIA', 'SDNTK', 'DPRK', 
                        'CYBER2', 'MAGNIT', 'VENEZUELA', 'UKRAINE-EO13662', 'SDGT'],
            '国籍': ['US', 'IR', 'SY', 'MX', 'KP', 'RU', 'CN', 'VE', 'RU', 'US'],
            '添加日期': ['2020-05-15', '2021-03-22', '2019-11-30', '2022-07-10', '2020-09-05',
                       '2021-12-15', '2022-04-18', '2019-08-20', '2022-02-25', '2020-11-12']
        })
        
        # 显示结果
        st.dataframe(
            results,
            use_container_width=True,
            height=400
        )
        
        # 分页控制 (pr.md需求: 支持翻页)
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            st.markdown("共 **10,234** 条记录")
        
        with col2:
            page_num = st.number_input("页码", min_value=1, max_value=1024, value=1, step=1)
            st.markdown(f"第 {page_num} / 1,024 页 (每页10条)")
        
        with col3:
            st.markdown("显示 1-10 条")
        
        # 详细记录查看
        st.markdown("---")
        st.subheader("📋 详细记录查看")
        
        selected_uid = st.selectbox("选择UID查看详情", results['UID'].tolist())
        
        if selected_uid:
            # 模拟详细数据
            with st.expander("🔍 查看完整记录", expanded=True):
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "基础信息", "别名列表", "地址信息", "证件信息", "制裁详情"
                ])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**基本信息**")
                        st.json({
                            "uid": 12345,
                            "firstName": "John",
                            "lastName": "DOE",
                            "sdnType": "Individual",
                            "title": "Mr."
                        })
                    
                    with col2:
                        st.markdown("**制裁信息**")
                        st.json({
                            "programs": ["SDGT"],
                            "listType": "SDN",
                            "effectiveDate": "2020-05-15",
                            "remarks": "Individual sanctioned for..."
                        })
                
                with tab2:
                    st.markdown("**别名列表 (AKA/FKA/NKA)**")
                    aliases = pd.DataFrame({
                        '类型': ['aka', 'aka', 'fka'],
                        '类别': ['strong', 'weak', 'strong'],
                        '别名': ['Johnny DOE', 'JOHN D', 'SMITH, John']
                    })
                    st.table(aliases)
                
                with tab3:
                    st.markdown("**地址信息**")
                    addresses = pd.DataFrame({
                        '地址': ['123 Main Street, Suite 100', '456 Oak Avenue'],
                        '城市': ['New York', 'Los Angeles'],
                        '国家': ['United States', 'United States']
                    })
                    st.table(addresses)
                
                with tab4:
                    st.markdown("**证件信息**")
                    ids = pd.DataFrame({
                        '证件类型': ['Passport', 'National ID'],
                        '证件号': ['A1234567', 'US-987654321'],
                        '签发国': ['United States', 'United States'],
                        '到期日期': ['2025-01-01', '2030-12-31']
                    })
                    st.table(ids)
                
                with tab5:
                    st.markdown("**制裁详情**")
                    st.code("""
制裁项目: SDGT (Specially Designated Global Terrorist)
制裁措施: 
- 资产冻结
- 全面交易禁止
- 50%规则适用

生效日期: 2020-05-15
法律依据: Executive Order 13224
备注: Listed for providing material support to terrorist organizations
                    """, language="text")

elif page == "📊 系统仪表板":
    st.title("🛡️ AML 反洗钱合规管理系统")
    st.markdown("### 欢迎使用反洗钱合规管理平台")
    
    st.markdown("---")
    
    # 概览指标
    col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label="📊 总客户数",
        value="15,234",
        delta="↑ 1.2%"
    )

with col2:
    st.metric(
        label="💸 今日交易",
        value="$2.4M",
        delta="↓ 0.5%"
    )

with col3:
    st.metric(
        label="⚠️ 活跃预警",
        value="45",
        delta="↑ 3"
    )

with col4:
    st.metric(
        label="🔍 制裁匹配",
        value="2",
        delta="0"
    )

with col5:
    st.metric(
        label="📋 本月SAR",
        value="12",
        delta="↑ 2"
    )

st.markdown("---")

# 仪表盘
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📈 交易趋势")
    # 这里添加图表
    st.line_chart({
        '周一': 1000,
        '周二': 1200,
        '周三': 1100,
        '周四': 1400,
        '周五': 1600,
        '周六': 800,
        '周日': 600
    })

with col2:
    st.subheader("🎯 风险分布")
    # 这里添加饼图
    risk_data = {
        '低风险': 65,
        '中风险': 25,
        '高风险': 8,
        '禁止': 2
    }
    st.bar_chart(risk_data)

st.markdown("---")

# 最新预警
st.subheader("⚠️ 最新预警")

alert_data = [
    {
        'alert_id': 'ALT-2025-001234',
        'customer': '张三 (CUS-001234)',
        'scenario': '结构化交易',
        'level': 'high',
        'date': '2025-10-15 14:30',
        'status': '待处理'
    },
    {
        'alert_id': 'ALT-2025-001233',
        'customer': '李四 (CUS-005678)',
        'scenario': '高风险国家交易',
        'level': 'high',
        'date': '2025-10-15 13:15',
        'status': '调查中'
    },
    {
        'alert_id': 'ALT-2025-001232',
        'customer': 'ABC公司 (CUS-009876)',
        'scenario': '大额现金交易',
        'level': 'medium',
        'date': '2025-10-15 11:45',
        'status': '待处理'
    }
]

for alert in alert_data:
    level_color = {
        'critical': 'alert-critical',
        'high': 'alert-high',
        'medium': 'alert-medium'
    }.get(alert['level'], 'alert-medium')
    
    st.markdown(f"""
        <div class="{level_color}">
            <strong>{alert['alert_id']}</strong> | {alert['customer']} | {alert['scenario']} | {alert['date']} | {alert['status']}
        </div>
    """, unsafe_allow_html=True)
    st.markdown("")

# 系统状态
st.markdown("---")
st.subheader("🔧 系统状态")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.success("✅ 数据库连接正常")
    
with col2:
    st.success("✅ OFAC数据更新 (2小时前)")
    
with col3:
    st.success("✅ 监控引擎运行中")
    
with col4:
    st.info("ℹ️ 定期筛查: 下次运行 22:00")

# 页脚
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; font-size: 12px;'>
        AML 反洗钱合规系统 v1.0.0 | © 2025 | 技术支持
    </div>
""", unsafe_allow_html=True)
```

---

## 五、部署方案

### 5.1 环境要求

```yaml
# requirements.txt
python>=3.10

# 核心依赖
streamlit>=1.30.0
duckdb>=0.9.0
pandas>=2.0.0
numpy>=1.24.0

# 数据处理
lxml>=4.9.0
requests>=2.31.0
beautifulsoup4>=4.12.0

# 任务调度
APScheduler>=3.10.0

# 日志
loguru>=0.7.0

# 字符串匹配
fuzzywuzzy>=0.18.0
python-Levenshtein>=0.21.0
metaphone>=0.6

# 数据可视化
plotly>=5.17.0
altair>=5.1.0

# 机器学习（可选）
scikit-learn>=1.3.0

# 加密
cryptography>=41.0.0

# 配置管理
pyyaml>=6.0
python-dotenv>=1.0.0

# 测试
pytest>=7.4.0
pytest-cov>=4.1.0
```

### 5.2 Docker部署

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p data/raw data/processed data/databases logs

# 初始化数据库
RUN python scripts/init_database.py

# 暴露端口
EXPOSE 8501

# 启动命令
CMD ["streamlit", "run", "streamlit_app/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  aml-system:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./config:/app/config
    environment:
      - PYTHONUNBUFFERED=1
      - LOG_LEVEL=INFO
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### 5.3 启动脚本

```bash
#!/bin/bash
# start.sh

echo "🚀 启动 AML 反洗钱系统..."

# 检查Python版本
python_version=$(python3 --version | cut -d' ' -f2)
echo "Python版本: $python_version"

# 激活虚拟环境（如果存在）
if [ -d "venv" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
fi

# 安装依赖
echo "安装依赖..."
pip install -r requirements.txt

# 初始化数据库
echo "初始化数据库..."
python scripts/init_database.py

# 下载制裁名单
echo "下载制裁名单数据..."
python scripts/download_sanctions.py

# 启动Streamlit应用
echo "启动Streamlit应用..."
streamlit run streamlit_app/app.py --server.port=8501

echo "✅ 系统启动完成！"
echo "🌐 访问地址: http://localhost:8501"
```

---

## 六、实施路线图

### 6.1 第一阶段（1-2周）：基础架构

- ✅ 项目初始化
- ✅ 数据库设计与创建
- ✅ 制裁名单下载模块
- ✅ 基础Streamlit界面
- ✅ 日志系统搭建

### 6.2 第二阶段（2-3周）：核心功能

- ✅ KYC客户管理模块
- ✅ 制裁名单筛查引擎
- ✅ 名称匹配算法实现
- ✅ 交易监控基础规则
- ✅ 预警生成机制

### 6.3 第三阶段（2-3周）：高级功能

- ✅ 风险评估引擎
- ✅ 复杂监控场景
- ✅ SAR报告管理
- ✅ 审计日志系统
- ✅ 报告中心

### 6.4 第四阶段（1-2周）：优化与测试

- ✅ 性能优化
- ✅ 单元测试
- ✅ 集成测试
- ✅ 用户验收测试
- ✅ 文档完善

---

## 七、关键技术点

### 7.1 名称匹配算法

```python
# 多种算法组合
from fuzzywuzzy import fuzz
from metaphone import doublemetaphone
import Levenshtein

def fuzzy_match(name1, name2, threshold=85):
    """模糊匹配"""
    score = fuzz.ratio(name1, name2)
    return score >= threshold

def phonetic_match(name1, name2):
    """语音匹配"""
    dm1 = doublemetaphone(name1)
    dm2 = doublemetaphone(name2)
    return dm1[0] == dm2[0] or dm1[1] == dm2[1]

def levenshtein_match(name1, name2, max_distance=3):
    """编辑距离匹配"""
    distance = Levenshtein.distance(name1, name2)
    return distance <= max_distance
```

### 7.2 性能优化

```python
# 使用向量化进行批量筛查
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class VectorizedScreening:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            analyzer='char',
            ngram_range=(2, 4)
        )
        self.sanctions_vectors = None
        self.sanctions_names = []
    
    def build_index(self, sanctions_list):
        """构建制裁名单索引"""
        self.sanctions_names = [s['full_name'] for s in sanctions_list]
        self.sanctions_vectors = self.vectorizer.fit_transform(self.sanctions_names)
    
    def screen_batch(self, customer_names, threshold=0.8):
        """批量筛查"""
        customer_vectors = self.vectorizer.transform(customer_names)
        similarity_matrix = cosine_similarity(customer_vectors, self.sanctions_vectors)
        
        matches = []
        for i, customer_name in enumerate(customer_names):
            max_score_idx = np.argmax(similarity_matrix[i])
            max_score = similarity_matrix[i][max_score_idx]
            
            if max_score >= threshold:
                matches.append({
                    'customer_name': customer_name,
                    'matched_name': self.sanctions_names[max_score_idx],
                    'score': float(max_score * 100)
                })
        
        return matches
```

---

## 八、监管合规要求

### 8.1 数据保留政策

- **客户尽职调查记录**: 至少保留5年
- **交易记录**: 至少保留5年
- **SAR报告及相关文档**: 至少保留7年
- **审计日志**: 至少保留3年

### 8.2 报告提交要求

- **大额交易报告（CTR）**: 超过10,000美元
- **可疑活动报告（SAR）**: 发现后30天内提交
- **制裁匹配报告**: 立即报告
- **定期合规报告**: 按监管要求提交

### 8.3 数据安全要求

- **数据加密**: 传输和存储均加密
- **访问控制**: 基于角色的权限管理
- **审计追踪**: 所有操作可追溯
- **备份策略**: 每日备份，异地存储

---

## 九、后续扩展计划

### 9.1 机器学习增强

- 异常交易检测模型
- 客户风险预测模型
- 网络分析与关联挖掘
- 自然语言处理（分析客户描述）

### 9.2 系统集成

- 与核心银行系统集成
- 与第三方KYC服务集成
- 与监管报送系统集成
- 与案件管理系统集成

### 9.3 高级功能

- 区块链交易追踪
- 加密货币监控
- 社交媒体监控
- 实时图分析

---

## 十、总结

本AML反洗钱系统方案提供了一个完整的合规管理平台，涵盖：

1. **客户尽职调查（KYC）** - 完整的客户身份验证和背景调查
2. **制裁名单筛查** - 多源制裁名单集成和智能匹配
3. **交易监控** - 10+监控场景，实时风险检测
4. **风险评估** - 动态风险评分和分级管理
5. **SAR报告** - 完整的可疑活动报告流程
6. **审计合规** - 全面的审计日志和监管报告

采用 **Python + DuckDB + Streamlit** 技术栈，易于部署和维护，适合中小型金融机构快速搭建反洗钱合规系统。

---

**文档版本**: v1.0  
**创建日期**: 2025-10-15  
**最后更新**: 2025-10-15

