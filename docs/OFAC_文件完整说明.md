# OFAC SDN List 文件完整说明

> 📊 基于OFAC官方网站实际文件信息 (更新日期: 2025-10-14)

## 📋 目录

- [一、文件清单](#一文件清单)
- [二、文件关联关系](#二文件关联关系)
- [三、使用方法指南](#三使用方法指南)
- [四、下载策略](#四下载策略)
- [五、数据处理流程](#五数据处理流程)

---

## 一、文件清单

### 1.1 XML格式系列

#### 🔹 SDN_ENHANCED.XML (增强版) ⭐ **推荐**

| 属性 | 值 |
|-----|---|
| **文件大小** | 98.94 MB |
| **压缩版本** | SDN_ENHANCED.ZIP (6.06 MB) |
| **压缩率** | 93.9% |
| **带宽节省** | 节省 92.88 MB |
| **架构文件** | ENHANCED_XML.xsd |
| **命名空间** | `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML` |
| **数据完整度** | ⭐⭐⭐⭐⭐ (最完整) |
| **推荐场景** | 生产环境、完整数据需求 |

**特点**:
- ✅ 包含所有基础字段
- ✅ 完整的别名系统（包含强/弱分类）
- ✅ 详细的地址信息
- ✅ 完整的证件列表（含签发/到期日期）
- ✅ 国籍和公民身份信息
- ✅ 出生日期和出生地列表
- ✅ 船只详细信息（如适用）
- ✅ 完整的备注字段

#### 🔹 SDN_ADVANCED.XML (高级版)

| 属性 | 值 |
|-----|---|
| **文件大小** | 114.59 MB |
| **压缩版本** | SDN_ADVANCED.ZIP (5.13 MB) |
| **压缩率** | 95.5% |
| **带宽节省** | 节省 109.46 MB |
| **架构文件** | ADVANCED_XML.xsd |
| **命名空间** | `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML` |
| **数据完整度** | ⭐⭐⭐⭐⭐ (最详细) |
| **推荐场景** | 关系图谱分析、复杂数据挖掘 |

**特点**:
- ✅ 所有SDN_ENHANCED的功能
- ✅ **ReferenceValueSets** (参考值集) - 枚举类型定义
- ✅ **DistinctParties** (主体系统) - 复杂实体关系
- ✅ **ProfileRelationships** (关系系统) - 主体间关联
- ✅ **SanctionsEntries** (制裁条目) - 详细制裁措施
- ✅ **Feature/FeatureVersion** - 特征和版本控制
- ✅ **Location结构化数据** - 地理位置详细信息
- ✅ **IDRegDocuments** - 完整证件系统
- ✅ **版本控制** (Version/DeltaAction)

#### 🔹 SDN.XML (基础版)

| 属性 | 值 |
|-----|---|
| **文件大小** | 26.17 MB |
| **压缩版本** | SDN_XML.ZIP (2.29 MB) |
| **压缩率** | 91.2% |
| **带宽节省** | 节省 23.88 MB |
| **架构文件** | XML.xsd |
| **命名空间** | `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML` |
| **数据完整度** | ⭐⭐⭐ (基础) |
| **推荐场景** | 快速集成、简单筛查系统 |

**特点**:
- ✅ 核心SDN信息
- ✅ 基础别名列表
- ✅ 简单地址信息
- ✅ 制裁项目列表
- ✅ 基础证件信息

### 1.2 CSV格式系列

#### 主文件组

| 文件名 | 大小 | 内容 | 记录类型 |
|-------|------|------|---------|
| **SDN.CSV** | 5.06 MB | 主要SDN名单 | 主表 |
| **ADD.CSV** | 1.54 MB | 地址信息 | 关联表 |
| **ALT.CSV** | 1.00 MB | 别名信息 | 关联表 |
| **SDN_COMMENTS.CSV** | 27.46 KB | 备注溢出数据 | 补充表 |

**总大小**: 7.63 MB

#### 字段说明

**SDN.CSV 主表字段**:
```csv
ent_num,SDN_Name,SDN_Type,Program,Title,Call_Sign,Vess_type,Tonnage,GRT,Vess_flag,Vess_owner,Remarks
```

| 字段 | 类型 | 大小 | 说明 |
|-----|------|------|------|
| `ent_num` | number | 10 | 唯一标识符 (主键) |
| `SDN_Name` | text | 350 | SDN名称 |
| `SDN_Type` | text | 12 | 类型 (Individual/Entity/Vessel) |
| `Program` | text | 200 | 制裁项目 |
| `Title` | text | 200 | 个人头衔 |
| `Call_Sign` | text | 8 | 船只呼号 |
| `Vess_type` | text | 25 | 船只类型 |
| `Tonnage` | text | 14 | 吨位 |
| `GRT` | text | 8 | 总登记吨位 |
| `Vess_flag` | text | 40 | 船旗国 |
| `Vess_owner` | text | 150 | 船东 |
| `Remarks` | text | 1000 | **备注** (含DOB/POB/别名等,超出部分见SDN_COMMENTS.CSV) |

**ADD.CSV 地址表字段**:
```csv
Ent_num,Add_num,Address,City/State/Province/Postal Code,Country,Add_remarks
```

| 字段 | 类型 | 大小 | 说明 |
|-----|------|------|------|
| `Ent_num` | number | 10 | 关联主表 (外键) |
| `Add_num` | number | 10 | 地址唯一ID |
| `Address` | text | 750 | 街道地址 |
| `City/State/Province/Postal Code` | text | 116 | 城市/州/邮编 |
| `Country` | text | 250 | 国家 |
| `Add_remarks` | text | 200 | 地址备注 |

**ALT.CSV 别名表字段**:
```csv
ent_num,alt_num,alt_type,alt_name,alt_remarks
```

| 字段 | 类型 | 大小 | 说明 |
|-----|------|------|------|
| `ent_num` | number | 10 | 关联主表 (外键) |
| `alt_num` | number | 10 | 别名唯一ID |
| `alt_type` | text | 8 | 类型 (aka/fka/nka) |
| `alt_name` | text | 350 | 别名 |
| `alt_remarks` | text | 200 | 别名备注 |

**SDN_COMMENTS.CSV 备注溢出表**:
- 与SDN.CSV相同结构
- Remarks字段**无长度限制**
- 用于存储超过1000字符的备注

### 1.3 固定宽度格式系列

| 文件名 | 大小 | 对应CSV | 行宽 |
|-------|------|---------|------|
| **SDN.FF** | 35.13 MB | SDN.CSV | 2018字符 |
| **ADD.FF** | 30.59 MB | ADD.CSV | 1337字符 |
| **ALT.FF** | 11.06 MB | ALT.CSV | 579字符 |
| **SDN_COMMENTS.FF** | 101.67 KB | SDN_COMMENTS.CSV | 无限制 |

**总大小**: 76.88 MB

**特点**:
- ✅ 固定位置字段，适合遗留系统
- ✅ 字段位置在DAT_SPEC.TXT中定义
- ✅ 使用`-0-`表示null值
- ✅ 记录以回车符分隔

### 1.4 人类可读格式

| 文件名 | 格式 | 用途 | 更新 |
|-------|------|------|------|
| **SDNLIST.PDF** | PDF | 完整SDN名单 | 定期 |
| **SDNNEW25.PDF** | PDF | 2025年变更记录 | 每次变更 |

**特点**:
- ✅ 格式化良好，易于阅读
- ✅ 可打印
- ✅ 包含所有信息
- ⚠️ 不适合机器处理

### 1.5 技术文档

| 文件名 | 类型 | 用途 | 大小 |
|-------|------|------|------|
| **XML.xsd** | XSD Schema | 基础XML架构定义 | ~10 KB |
| **ADVANCED_XML.xsd** | XSD Schema | 高级XML架构定义 | ~50 KB |
| **ENHANCED_XML.xsd** | XSD Schema | 增强XML架构定义 | ~30 KB |
| **DAT_SPEC.TXT** | 文本文档 | CSV/FF格式规范 | ~15 KB |

---

## 二、文件关联关系

### 2.1 CSV文件关联结构

```
SDN.CSV (主表)
  ├── 字段: ent_num (主键)
  │
  ├── ADD.CSV (地址表) ─── 1:N 关系
  │   └── 通过 ent_num (外键) 关联
  │   └── 一个SDN可以有多个地址
  │
  ├── ALT.CSV (别名表) ─── 1:N 关系
  │   └── 通过 ent_num (外键) 关联
  │   └── 一个SDN可以有多个别名
  │
  └── SDN_COMMENTS.CSV (备注溢出表) ─── 1:1 关系
      └── 通过 ent_num (外键) 关联
      └── 仅当Remarks超过1000字符时使用
```

### 2.2 固定宽度文件关联

```
SDN.FF (主表)
  ├── 位置: 字符 1-10 (ent_num)
  │
  ├── ADD.FF (地址表)
  │   └── 通过记录中的 ent_num (位置 1-10) 关联
  │
  ├── ALT.FF (别名表)
  │   └── 通过记录中的 ent_num (位置 1-10) 关联
  │
  └── SDN_COMMENTS.FF (备注溢出表)
      └── 通过记录中的 ent_num (位置 1-10) 关联
```

### 2.3 XML文件结构

**基础XML (SDN.XML)**:
```xml
<sdnList>
  <publshInformation/>
  <sdnEntry> (多个)
    ├── 基础信息 (uid, name, type)
    ├── programList (制裁项目)
    ├── idList (证件列表)
    ├── akaList (别名列表)
    ├── addressList (地址列表)
    └── 其他列表...
  </sdnEntry>
</sdnList>
```

**高级XML (SDN_ADVANCED.XML)**:
```xml
<Sanctions>
  ├── DateOfIssue
  ├── ReferenceValueSets (枚举定义)
  │   ├── CountryValues
  │   ├── SanctionsProgramValues
  │   ├── PartyTypeValues
  │   └── ...
  ├── Locations (位置数据)
  ├── IDRegDocuments (证件数据)
  ├── DistinctParties (主体)
  │   └── Profile
  │       ├── Identity
  │       │   └── Alias
  │       │       └── DocumentedName
  │       └── Feature
  ├── ProfileRelationships (关系)
  ├── SanctionsEntries (制裁条目)
  │   ├── EntryEvent
  │   ├── SanctionsMeasure
  │   └── SupportingInfo
  └── SanctionsEntryLinks (条目链接)
```

### 2.4 数据一致性

所有格式包含**相同的核心数据**，但表现形式不同：

| 数据元素 | SDN.CSV | SDN.XML | SDN_ADVANCED.XML |
|---------|---------|---------|------------------|
| **核心信息** | ✅ | ✅ | ✅ |
| **别名** | ALT.CSV | `<akaList>` | `Alias` + `DocumentedName` |
| **地址** | ADD.CSV | `<addressList>` | `Location` |
| **证件** | Remarks字段 | `<idList>` | `IDRegDocument` |
| **关系数据** | ❌ | ❌ | ✅ `ProfileRelationship` |
| **特征数据** | ❌ | ❌ | ✅ `Feature/FeatureVersion` |
| **参考值** | ❌ | ❌ | ✅ `ReferenceValueSets` |

---

## 三、使用方法指南

### 3.1 按业务场景选择

#### 场景1: 实时交易筛查系统

**推荐方案**: XML格式 (SDN_ENHANCED.ZIP)

**理由**:
- ✅ 单文件包含所有关联数据
- ✅ 无需处理多表关联
- ✅ 解析速度快
- ✅ 数据完整性高

**实施步骤**:
```bash
# 1. 下载并解压
wget https://sanctionslist.ofac.treas.gov/...SDN_ENHANCED.ZIP
unzip SDN_ENHANCED.ZIP

# 2. 验证XSD架构
wget https://sanctionslist.ofac.treas.gov/...ENHANCED_XML.xsd

# 3. 解析并导入数据库
python ofac_xml_parser.py --input SDN_ENHANCED.XML --db ofac.db
```

#### 场景2: 批量数据分析

**推荐方案**: CSV格式系列

**理由**:
- ✅ 易于导入数据分析工具
- ✅ Excel直接打开
- ✅ SQL直接查询
- ✅ 可用Pandas处理

**实施步骤**:
```python
import pandas as pd

# 1. 加载主表
sdn = pd.read_csv('SDN.CSV')

# 2. 加载关联表
addresses = pd.read_csv('ADD.CSV')
aliases = pd.read_csv('ALT.CSV')
comments = pd.read_csv('SDN_COMMENTS.CSV')

# 3. 合并数据
df = sdn.merge(addresses, left_on='ent_num', right_on='Ent_num', how='left')
df = df.merge(aliases, on='ent_num', how='left')

# 4. 处理溢出备注
df = df.merge(comments[['ent_num', 'Remarks']], 
              on='ent_num', 
              how='left', 
              suffixes=('', '_full'))
```

#### 场景3: 关系图谱分析

**推荐方案**: SDN_ADVANCED.ZIP

**理由**:
- ✅ 完整的关系数据
- ✅ ProfileRelationship定义
- ✅ 特征和版本控制
- ✅ 支持图数据库导入

**实施步骤**:
```python
from lxml import etree
import networkx as nx

# 1. 解析XML
tree = etree.parse('SDN_ADVANCED.XML')

# 2. 构建关系图
G = nx.DiGraph()

# 3. 添加节点
for profile in tree.findall('.//Profile'):
    profile_id = profile.get('ID')
    G.add_node(profile_id)

# 4. 添加关系边
for rel in tree.findall('.//ProfileRelationship'):
    from_id = rel.get('From-ProfileID')
    to_id = rel.get('To-ProfileID')
    rel_type = rel.get('RelationTypeID')
    G.add_edge(from_id, to_id, type=rel_type)

# 5. 分析
# 找出所有关联实体
connected = nx.ancestors(G, target_node)
```

#### 场景4: 遗留系统集成

**推荐方案**: 固定宽度格式 (.FF)

**理由**:
- ✅ 兼容老系统
- ✅ 固定位置解析
- ✅ 批处理友好

**实施步骤**:
```python
# 固定宽度解析
with open('SDN.FF', 'r') as f:
    for line in f:
        ent_num = line[0:10].strip()
        sdn_name = line[10:360].strip()
        sdn_type = line[360:372].strip()
        program = line[372:572].strip()
        # ... 其他字段
```

### 3.2 下载流程最佳实践

#### 标准下载流程

```python
import requests
import hashlib
from pathlib import Path

def download_ofac_data():
    """
    OFAC数据标准下载流程
    """
    base_url = "https://sanctionslist.ofac.treas.gov"
    
    files_to_download = [
        {
            'name': 'SDN_ENHANCED.ZIP',
            'url': f'{base_url}/...SDN_ENHANCED.ZIP',
            'size': 6.06 * 1024 * 1024,  # 6.06 MB
            'md5': None  # OFAC提供MD5校验
        }
    ]
    
    for file_info in files_to_download:
        print(f"下载 {file_info['name']}...")
        
        # 1. 下载文件
        response = requests.get(file_info['url'], stream=True)
        response.raise_for_status()
        
        # 2. 保存文件
        filepath = Path(file_info['name'])
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # 3. 验证大小
        actual_size = filepath.stat().st_size
        expected_size = file_info['size']
        
        if abs(actual_size - expected_size) > expected_size * 0.01:  # 1%误差
            print(f"⚠️ 文件大小异常: 预期 {expected_size/1024/1024:.2f}MB, "
                  f"实际 {actual_size/1024/1024:.2f}MB")
        
        # 4. 计算MD5 (如果提供)
        if file_info['md5']:
            md5 = hashlib.md5()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    md5.update(chunk)
            
            if md5.hexdigest() != file_info['md5']:
                print(f"❌ MD5校验失败")
            else:
                print(f"✅ MD5校验通过")
        
        print(f"✅ {file_info['name']} 下载完成")
```

### 3.3 数据更新策略

#### 更新频率建议

| 业务类型 | 下载频率 | 文件选择 | 自动化 |
|---------|---------|---------|--------|
| **高风险金融** | 每日4次 | SDN_ENHANCED.ZIP | ✅ 必须 |
| **一般金融** | 每日1-2次 | SDN_ENHANCED.ZIP | ✅ 推荐 |
| **低风险业务** | 每周1-2次 | SDN.ZIP | ⚠️ 可选 |
| **合规审查** | 按需 | SDNLIST.PDF | ❌ 手动 |

#### 自动更新脚本

```python
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import hashlib

class OFACAutoUpdater:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.last_md5 = {}
    
    def check_and_update(self, file_type='enhanced'):
        """检查并更新OFAC数据"""
        
        file_configs = {
            'enhanced': {
                'url': 'https://sanctionslist.ofac.treas.gov/...SDN_ENHANCED.ZIP',
                'filename': 'SDN_ENHANCED.ZIP',
                'size': 6.06 * 1024 * 1024
            },
            'advanced': {
                'url': 'https://sanctionslist.ofac.treas.gov/...SDN_ADVANCED.ZIP',
                'filename': 'SDN_ADVANCED.ZIP',
                'size': 5.13 * 1024 * 1024
            },
            'basic': {
                'url': 'https://sanctionslist.ofac.treas.gov/...SDN_XML.ZIP',
                'filename': 'SDN_XML.ZIP',
                'size': 2.29 * 1024 * 1024
            }
        }
        
        config = file_configs[file_type]
        
        print(f"[{datetime.now()}] 检查 {config['filename']} 更新...")
        
        # 下载文件
        filepath = self.download_file(config['url'], config['filename'])
        
        # 计算MD5
        current_md5 = self.calculate_md5(filepath)
        
        # 检查是否有更新
        if file_type in self.last_md5 and current_md5 == self.last_md5[file_type]:
            print("无更新")
            return False
        
        print(f"发现更新! MD5: {current_md5}")
        
        # 解压并处理
        self.process_file(filepath, file_type)
        
        # 更新MD5
        self.last_md5[file_type] = current_md5
        
        # 发送通知
        self.send_notification(f"OFAC {file_type} 数据已更新")
        
        return True
    
    def start_scheduler(self, file_type='enhanced', interval='daily'):
        """启动定时任务"""
        
        if interval == 'daily':
            # 每日更新4次: 00:00, 06:00, 12:00, 18:00
            self.scheduler.add_job(
                lambda: self.check_and_update(file_type),
                'cron',
                hour='0,6,12,18',
                minute=0
            )
        elif interval == 'hourly':
            # 每小时更新
            self.scheduler.add_job(
                lambda: self.check_and_update(file_type),
                'interval',
                hours=1
            )
        elif interval == 'weekly':
            # 每周一更新
            self.scheduler.add_job(
                lambda: self.check_and_update(file_type),
                'cron',
                day_of_week='mon',
                hour=2,
                minute=0
            )
        
        self.scheduler.start()
        print(f"✅ OFAC自动更新调度器已启动 (间隔: {interval})")
```

---

## 四、下载策略

### 4.1 带宽优化方案

#### 压缩率对比

| 文件 | 原始大小 | 压缩大小 | 压缩率 | 节省带宽 |
|-----|---------|---------|--------|---------|
| SDN_ENHANCED.XML | 98.94 MB | 6.06 MB | 93.9% | 92.88 MB |
| SDN_ADVANCED.XML | 114.59 MB | 5.13 MB | 95.5% | 109.46 MB |
| SDN.XML | 26.17 MB | 2.29 MB | 91.2% | 23.88 MB |

**建议**:
- ✅ **总是下载ZIP文件** - 节省90%以上带宽
- ✅ **本地解压** - 一次下载，多次使用
- ✅ **保留压缩文件** - 便于归档和备份

#### 增量更新策略

```python
def incremental_update():
    """
    增量更新策略（仅下载有变化的文件）
    """
    
    # 1. 检查文件最后修改时间
    headers = requests.head(file_url).headers
    server_modified = headers.get('Last-Modified')
    
    # 2. 与本地文件比较
    local_modified = Path(local_file).stat().st_mtime
    
    # 3. 仅当服务器文件更新时下载
    if server_modified_time > local_modified:
        download_file(file_url, local_file)
    else:
        print("文件未更新，跳过下载")
```

### 4.2 存储优化方案

#### 文件保留策略

```
data/
├── current/                    # 当前使用的数据
│   ├── SDN_ENHANCED.XML
│   └── SDN_ENHANCED.ZIP       # 保留用于验证
│
├── archive/                    # 历史归档
│   ├── 2025-10-14/
│   │   └── SDN_ENHANCED.ZIP
│   ├── 2025-10-13/
│   │   └── SDN_ENHANCED.ZIP
│   └── ...
│
└── working/                    # 工作目录
    ├── parsed/                 # 解析后的数据
    └── temp/                   # 临时文件
```

**保留建议**:
- ✅ 当前数据: 保留XML和ZIP
- ✅ 历史数据: 仅保留ZIP (节省磁盘)
- ✅ 归档周期: 保留最近30天完整数据
- ✅ 长期归档: 每月1号的数据永久保留

---

## 五、数据处理流程

### 5.1 CSV处理完整流程

```python
class OFACCSVProcessor:
    """OFAC CSV数据处理器"""
    
    def process_all(self):
        """处理所有CSV文件"""
        
        # 1. 加载所有CSV
        print("步骤1: 加载CSV文件...")
        sdn = pd.read_csv('SDN.CSV')
        addresses = pd.read_csv('ADD.CSV')
        aliases = pd.read_csv('ALT.CSV')
        comments = pd.read_csv('SDN_COMMENTS.CSV')
        
        print(f"  - SDN记录: {len(sdn)}")
        print(f"  - 地址记录: {len(addresses)}")
        print(f"  - 别名记录: {len(aliases)}")
        print(f"  - 备注记录: {len(comments)}")
        
        # 2. 数据清洗
        print("\n步骤2: 数据清洗...")
        sdn = self.clean_data(sdn)
        addresses = self.clean_data(addresses)
        aliases = self.clean_data(aliases)
        
        # 3. 解析备注字段
        print("\n步骤3: 解析备注字段...")
        sdn['parsed_remarks'] = sdn['Remarks'].apply(self.parse_remarks)
        
        # 4. 合并完整备注
        print("\n步骤4: 合并完整备注...")
        sdn = sdn.merge(
            comments[['ent_num', 'Remarks']], 
            on='ent_num', 
            how='left', 
            suffixes=('', '_full')
        )
        
        # 5. 导入数据库
        print("\n步骤5: 导入数据库...")
        self.import_to_database(sdn, addresses, aliases)
        
        print("\n✅ 处理完成!")
        
        return sdn, addresses, aliases
    
    def clean_data(self, df):
        """数据清洗"""
        # 处理null值
        df = df.replace('-0-', None)
        
        # 去除空白
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].str.strip()
        
        return df
    
    def parse_remarks(self, remarks):
        """解析备注字段"""
        if pd.isna(remarks):
            return {}
        
        parsed = {
            'dobs': [],
            'pobs': [],
            'passports': [],
            'nationalities': [],
            'strong_aliases': [],
            'weak_aliases': []
        }
        
        parts = remarks.split(';')
        
        for part in parts:
            part = part.strip()
            
            # DOB
            if part.startswith('DOB'):
                parsed['dobs'].append(part[4:].strip())
            
            # POB
            elif part.startswith('POB'):
                parsed['pobs'].append(part[4:].strip())
            
            # Passport
            elif part.startswith('Passport'):
                parsed['passports'].append(part[9:].strip())
            
            # 弱别名 (带引号)
            elif "'" in part or '"' in part:
                alias = part.split("'")[1] if "'" in part else part.split('"')[1]
                parsed['weak_aliases'].append(alias)
            
            # 强别名
            elif 'a.k.a' in part.lower():
                alias = part.split('a.k.a.')[1].strip()
                parsed['strong_aliases'].append(alias)
        
        return parsed
```

### 5.2 XML处理完整流程

```python
class OFACXMLProcessor:
    """OFAC XML数据处理器"""
    
    def process_enhanced_xml(self, xml_path):
        """处理增强XML"""
        
        print("步骤1: 加载并验证XML...")
        tree = etree.parse(xml_path)
        
        # XSD验证
        if not self.validate_xsd(tree, 'ENHANCED_XML.xsd'):
            raise ValueError("XSD验证失败")
        
        print("步骤2: 提取发布信息...")
        pub_info = self.extract_publish_info(tree)
        print(f"  发布日期: {pub_info['date']}")
        print(f"  记录数: {pub_info['count']}")
        
        print("步骤3: 解析SDN条目...")
        entries = []
        for sdn_entry in tree.findall('.//sdnEntry'):
            entry = self.parse_sdn_entry(sdn_entry)
            entries.append(entry)
        
        print(f"  成功解析: {len(entries)} 条记录")
        
        print("步骤4: 导入数据库...")
        self.import_to_database(entries)
        
        print("✅ 处理完成!")
        
        return entries
```

### 5.3 质量检查流程

```python
def quality_check(data_source):
    """数据质量检查"""
    
    checks = []
    
    # 1. 记录数检查
    expected_count = 10000  # 从发布信息获取
    actual_count = len(data_source)
    
    if abs(actual_count - expected_count) > 10:
        checks.append({
            'check': 'record_count',
            'status': 'FAIL',
            'expected': expected_count,
            'actual': actual_count
        })
    
    # 2. 必填字段检查
    required_fields = ['ent_num', 'SDN_Name', 'SDN_Type', 'Program']
    
    for field in required_fields:
        null_count = data_source[field].isna().sum()
        if null_count > 0:
            checks.append({
                'check': f'{field}_not_null',
                'status': 'FAIL',
                'null_count': null_count
            })
    
    # 3. 数据类型检查
    # ent_num应该是数字
    if not data_source['ent_num'].dtype in ['int64', 'float64']:
        checks.append({
            'check': 'ent_num_numeric',
            'status': 'FAIL'
        })
    
    # 4. 枚举值检查
    valid_types = ['Individual', 'Entity', 'Vessel']
    invalid_types = data_source[~data_source['SDN_Type'].isin(valid_types)]
    
    if len(invalid_types) > 0:
        checks.append({
            'check': 'sdn_type_valid',
            'status': 'FAIL',
            'invalid_count': len(invalid_types)
        })
    
    # 5. 关联完整性检查 (CSV)
    if 'addresses' in globals():
        orphan_addresses = addresses[~addresses['Ent_num'].isin(data_source['ent_num'])]
        if len(orphan_addresses) > 0:
            checks.append({
                'check': 'address_integrity',
                'status': 'WARN',
                'orphan_count': len(orphan_addresses)
            })
    
    return checks
```

---

## 六、常见问题

### Q1: 应该下载哪个文件？

**A**: 根据需求选择：
- **生产环境**: `SDN_ENHANCED.ZIP` (6.06 MB) ⭐
- **关系分析**: `SDN_ADVANCED.ZIP` (5.13 MB)
- **快速集成**: `SDN_XML.ZIP` (2.29 MB)
- **数据分析**: CSV系列 (7.63 MB)
- **人工查阅**: `SDNLIST.PDF`

### Q2: 多久更新一次？

**A**: 
- **OFAC更新**: 实时，随时可能变化
- **下载建议**: 
  - 高风险业务: 每日4次
  - 一般业务: 每日1-2次
  - 低风险业务: 每周1-2次

### Q3: 如何处理备注溢出？

**A**: 
1. 先读取主文件(SDN.CSV)的Remarks字段
2. 如果字段长度=1000字符且被截断，查找SDN_COMMENTS.CSV
3. 使用ent_num关联获取完整备注
4. 合并两个备注字段

### Q4: 压缩文件是否安全？

**A**: 
- ✅ 压缩率90%+，大幅节省带宽
- ✅ ZIP格式标准，兼容性好
- ✅ 可验证MD5/SHA (如提供)
- ✅ 建议保留ZIP用于归档

### Q5: CSV和XML有什么区别？

**A**: 
- **CSV**: 多文件，需关联，适合数据库导入
- **XML**: 单文件，包含所有关联，适合程序处理
- **数据完整性**: 相同
- **处理复杂度**: CSV需要join，XML直接解析

---

## 七、总结

### 最佳实践

1. **✅ 总是下载ZIP格式** - 节省90%+带宽
2. **✅ 使用XSD验证** - 确保数据完整性
3. **✅ 保留历史版本** - 便于审计和回溯
4. **✅ 自动化更新** - 确保数据时效性
5. **✅ 质量检查** - 验证数据正确性

### 文件选择速查表

| 如果你需要... | 选择... |
|-------------|---------|
| 最完整的数据 | SDN_ENHANCED.ZIP ⭐ |
| 关系图谱分析 | SDN_ADVANCED.ZIP |
| 快速集成原型 | SDN_XML.ZIP |
| Excel分析 | CSV系列 |
| 打印或人工查阅 | SDNLIST.PDF |
| 追踪2025年变更 | SDNNEW25.PDF |
| 遗留系统 | FF系列 |

### 文件大小汇总

| 类别 | 未压缩 | 压缩 | 压缩率 |
|-----|--------|------|--------|
| **XML全部** | 239.7 MB | 13.48 MB | 94.4% |
| **CSV全部** | 7.63 MB | N/A | N/A |
| **FF全部** | 76.88 MB | N/A | N/A |

---

**文档版本**: v1.0  
**数据日期**: 2025-10-14  
**创建日期**: 2025-10-15  

**参考**: [OFAC官方网站](https://sanctionslist.ofac.treas.gov/)

