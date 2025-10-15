# OFAC 制裁名单 - 快速参考指南

> 📌 **快速上手指南** - 5分钟了解OFAC制裁名单的获取和使用

## 一、核心概念

### 1.1 两个主要名单

| 名单 | 说明 | 制裁力度 | 使用场景 |
|-----|------|---------|---------|
| **SDN List** | 特别指定国民名单 | ⚠️ 最严格 | **必须筛查** |
| **Consolidated List** | 综合制裁名单 | 📊 分级别 | 全面筛查 |

### 1.2 关键规则

#### 🔴 50% 规则
```
如果 SDN 持股 ≥ 50% → 自动视为 SDN
```

**示例**:
```
John DOE (SDN) ─┬─ 60% ─→ ABC Corp (未列入)
                │         └─ ❌ 自动被视为 SDN
                │
                └─ 30% ─→ XYZ Corp (未列入)
                           └─ ✅ 不触发规则
```

## 二、数据下载

### 2.1 推荐下载文件

| 优先级 | 文件 | 下载地址 | 说明 |
|-------|------|---------|------|
| ⭐ 1 | SDN_ENHANCED.XML | [下载](https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip) | **推荐** - 最完整数据 |
| 2 | consolidated.xml | [下载](https://www.treasury.gov/ofac/downloads/consolidated/consolidated.xml) | 综合名单 |
| 3 | sdn.csv | [下载](https://sanctionslist.ofac.treas.gov/Home/SdnList) | CSV格式 |

### 2.2 一键下载脚本

```python
import requests
import zipfile
from pathlib import Path

def download_ofac_sdn():
    """一键下载 OFAC SDN_ENHANCED"""
    
    # 1. 下载 ZIP
    url = "https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip"
    response = requests.get(url)
    
    # 2. 保存并解压
    zip_path = Path("sdn_enhanced.zip")
    zip_path.write_bytes(response.content)
    
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall("ofac_data")
    
    print("✅ 下载完成: ofac_data/SDN_ENHANCED.XML")

# 运行
download_ofac_sdn()
```

### 2.3 自动更新设置

```python
from apscheduler.schedulers.blocking import BlockingScheduler

scheduler = BlockingScheduler()

# 每日4次更新（推荐）
@scheduler.scheduled_job('cron', hour='0,8,12,18')
def auto_update():
    download_ofac_sdn()
    print(f"✅ OFAC数据已更新 - {datetime.now()}")

scheduler.start()
```

## 三、数据结构速查

### 3.1 XML 关键字段

```xml
<sdnEntry>
    <!-- 基础字段 -->
    <uid>12345</uid>                    <!-- 唯一ID -->
    <firstName>John</firstName>         <!-- 名 -->
    <lastName>DOE</lastName>            <!-- 姓 -->
    <sdnType>Individual</sdnType>       <!-- individual/entity/vessel -->
    
    <!-- 制裁项目 -->
    <programList>
        <program>SDGT</program>         <!-- 恐怖分子 -->
    </programList>
    
    <!-- 别名 -->
    <akaList>
        <aka>
            <firstName>Johnny</firstName>
            <lastName>DOE</lastName>
        </aka>
    </akaList>
    
    <!-- 出生信息 -->
    <dateOfBirthList>
        <dateOfBirthItem>
            <dateOfBirth>1980-01-01</dateOfBirth>
        </dateOfBirthItem>
    </dateOfBirthList>
    
    <!-- 国籍 -->
    <nationalityList>
        <nationality>
            <country>United States</country>
        </nationality>
    </nationalityList>
    
    <!-- 证件 -->
    <idList>
        <id>
            <idType>Passport</idType>
            <idNumber>A1234567</idNumber>
            <idCountry>United States</idCountry>
        </id>
    </idList>
</sdnEntry>
```

### 3.2 CSV 字段说明

| 字段 | 说明 | 示例 |
|-----|------|------|
| `ent_num` | 条目编号 | 12345 |
| `SDN_Name` | 姓名 | DOE, John |
| `SDN_Type` | 类型 | individual |
| `Program` | 制裁项目 | SDGT |
| `Remarks` | 备注（包含DOB等） | DOB 01 Jan 1980; Passport A1234567 |

## 四、筛查实现

### 4.1 基础筛查（5行代码）

```python
from fuzzywuzzy import fuzz

def basic_screening(customer_name, sdn_list):
    """基础OFAC筛查"""
    for sdn in sdn_list:
        score = fuzz.ratio(customer_name.upper(), sdn['name'].upper())
        if score >= 85:
            return {'match': True, 'sdn': sdn, 'score': score}
    return {'match': False}

# 使用
result = basic_screening("John DOE", sdn_list)
if result['match']:
    print(f"⚠️ SDN匹配: {result['sdn']['name']} (分数: {result['score']})")
```

### 4.2 完整筛查流程

```python
def full_ofac_screening(customer):
    """完整OFAC筛查流程"""
    
    # 1️⃣ SDN名单筛查
    sdn_result = screen_sdn(customer['name'])
    if sdn_result['match'] and sdn_result['score'] >= 95:
        return {
            'action': 'BLOCK',
            'reason': 'SDN精确匹配',
            'details': sdn_result
        }
    
    # 2️⃣ 多维度验证
    if sdn_result['match']:
        # 验证出生日期
        if customer.get('dob') == sdn_result['dob']:
            return {'action': 'BLOCK', 'reason': 'SDN匹配+DOB确认'}
        
        # 验证国籍
        if customer.get('nationality') in sdn_result['nationalities']:
            return {'action': 'MANUAL_REVIEW', 'reason': 'SDN疑似匹配'}
    
    # 3️⃣ 50%规则检查
    if customer.get('entity_id'):
        ownership_check = check_50_percent_rule(customer['entity_id'])
        if ownership_check['is_blocked']:
            return {
                'action': 'BLOCK',
                'reason': '触发50%规则',
                'details': ownership_check
            }
    
    # 4️⃣ 通过筛查
    return {'action': 'APPROVE'}
```

## 五、制裁项目代码

### 5.1 常用代码

| 代码 | 中文名称 | 说明 |
|-----|---------|------|
| **SDGT** | 全球恐怖分子 | 恐怖组织/个人 |
| **SDNTK** | 毒品贩运头目 | 毒品相关 |
| **IRAN** | 伊朗制裁 | 伊朗政府/实体 |
| **DPRK** | 朝鲜制裁 | 朝鲜政府/实体 |
| **SYRIA** | 叙利亚制裁 | 叙利亚政府 |
| **CYBER2** | 网络攻击 | 网络犯罪 |
| **MAGNIT** | 侵犯人权 | 人权违规者 |

### 5.2 风险等级

```python
PROGRAM_RISK_LEVEL = {
    'SDGT': 'CRITICAL',      # 恐怖分子 - 立即阻止
    'SDNTK': 'CRITICAL',     # 毒品 - 立即阻止
    'IRAN': 'HIGH',          # 国家制裁 - 阻止
    'DPRK': 'HIGH',          # 国家制裁 - 阻止
    'CYBER2': 'HIGH',        # 网络攻击 - 阻止
    'MAGNIT': 'MEDIUM'       # 人权 - 审查
}
```

## 六、合规要求

### 6.1 必须执行

| 要求 | 频率 | 说明 |
|-----|------|------|
| ✅ **下载更新** | 每日≥1次 | 高风险业务：每日3-4次 |
| ✅ **客户筛查** | 入职时 | 新客户必须筛查 |
| ✅ **交易筛查** | 实时 | 每笔交易前筛查 |
| ✅ **定期重筛** | 按风险等级 | 高风险每日，低风险每月 |
| ✅ **记录保存** | 5年 | 所有筛查记录 |

### 6.2 发现匹配后

```
1️⃣ 立即停止交易 ⛔
2️⃣ 冻结相关资产 🔒
3️⃣ 10日内报告OFAC 📧
4️⃣ 保留所有记录 📁
5️⃣ 咨询法律顾问 👨‍⚖️
```

### 6.3 报告方式

```python
# OFAC报告信息
OFAC_CONTACT = {
    'email': 'OFAC.Feedback@treasury.gov',
    'hotline': '1-800-540-6322',
    'fax': '202-622-1657',
    'online': 'https://ofac.treasury.gov/'
}

def report_to_ofac(match_details):
    """向OFAC报告SDN匹配"""
    
    report = f"""
    【OFAC制裁匹配报告】
    
    报告机构: {INSTITUTION_NAME}
    报告日期: {datetime.now()}
    
    匹配客户: {match_details['customer_name']}
    匹配SDN: {match_details['sdn_name']}
    匹配分数: {match_details['score']}
    
    已采取行动: 冻结资产，阻止交易
    """
    
    # 发送邮件到OFAC
    send_email(OFAC_CONTACT['email'], report)
```

## 七、匹配算法速查

### 7.1 多层匹配策略

| 层级 | 算法 | 阈值 | 适用场景 |
|-----|------|------|---------|
| L1 | 精确匹配 | 100% | 完全相同 |
| L2 | Levenshtein | ≥90% | 拼写错误 |
| L3 | Fuzzy | ≥85% | 名称变体 |
| L4 | Token | ≥80% | 词序不同 |
| L5 | Phonetic | ≥75% | 发音相似 |

### 7.2 快速实现

```python
from fuzzywuzzy import fuzz
import Levenshtein

def match_score(name1, name2):
    """计算匹配分数"""
    
    # 精确匹配
    if name1.upper() == name2.upper():
        return 100
    
    # Levenshtein距离
    lev_score = (1 - Levenshtein.distance(name1, name2) / max(len(name1), len(name2))) * 100
    
    # Fuzzy匹配
    fuzzy_score = fuzz.ratio(name1, name2)
    
    # Token匹配
    token_score = fuzz.token_set_ratio(name1, name2)
    
    # 取最高分
    return max(lev_score, fuzzy_score, token_score)
```

## 八、常见问题速答

### Q1: 多久更新一次？
**A**: 最低每日1次，推荐高风险业务每日3-4次

### Q2: 同名但不是SDN怎么办？
**A**: 多维度验证（DOB、国籍、证件），人工审核高分匹配

### Q3: 50%规则如何计算？
**A**: SDN直接+间接持股≥50%即触发，需追溯到最终受益人

### Q4: 非SDN名单可以交易吗？
**A**: 取决于具体名单，SSI等有特定限制，建议咨询法律顾问

### Q5: 发现SDN后怎么办？
**A**: 立即停止交易 → 冻结资产 → 10日内报告OFAC → 保留记录

### Q6: 域外适用吗？
**A**: 是！涉及美元、美国金融系统、美国人的交易都适用

## 九、工具和资源

### 9.1 在线工具

| 工具 | 地址 | 用途 |
|-----|------|------|
| SDN搜索 | https://sanctionslist.ofac.treas.gov/ | 在线查询 |
| 制裁项目 | https://ofac.treasury.gov/sanctions-programs-and-country-information | 项目说明 |

### 9.2 推荐库

```bash
# Python依赖
pip install requests lxml fuzzywuzzy python-Levenshtein

# 数据库
pip install duckdb pandas

# 任务调度
pip install apscheduler
```

### 9.3 示例代码仓库

```bash
# 完整示例代码
git clone https://github.com/your-repo/ofac-screening
cd ofac-screening
python ofac_downloader.py  # 下载数据
python ofac_screening.py   # 运行筛查
```

## 十、检查清单

使用此清单确保OFAC合规实施完整：

- [ ] 设置自动下载（每日≥1次）
- [ ] 实现客户入职筛查
- [ ] 实现交易实时筛查
- [ ] 配置50%规则检查
- [ ] 设置多维度匹配（姓名+DOB+国籍+证件）
- [ ] 建立人工审核流程
- [ ] 配置误报管理
- [ ] 设置OFAC报告流程
- [ ] 实现审计日志记录
- [ ] 配置5年数据保留
- [ ] 准备员工培训材料
- [ ] 定期测试系统功能

---

## 快速启动代码

```python
#!/usr/bin/env python3
"""
OFAC 筛查系统 - 快速启动
使用: python ofac_quick_start.py
"""

import requests
import zipfile
from lxml import etree
from fuzzywuzzy import fuzz
from pathlib import Path

# 1. 下载OFAC数据
def download_ofac():
    url = "https://www.treasury.gov/ofac/downloads/sdn_enhanced.zip"
    r = requests.get(url)
    Path("sdn.zip").write_bytes(r.content)
    with zipfile.ZipFile("sdn.zip") as z:
        z.extractall("ofac_data")
    print("✅ OFAC数据已下载")

# 2. 解析XML
def parse_xml():
    tree = etree.parse("ofac_data/SDN_ENHANCED.XML")
    sdn_list = []
    for entry in tree.findall('.//sdnEntry'):
        sdn_list.append({
            'uid': entry.findtext('uid'),
            'name': f"{entry.findtext('firstName')} {entry.findtext('lastName')}".strip(),
            'type': entry.findtext('sdnType'),
            'programs': [p.text for p in entry.findall('.//program')]
        })
    print(f"✅ 解析完成: {len(sdn_list)} 条SDN记录")
    return sdn_list

# 3. 筛查函数
def screen(customer_name, sdn_list):
    best_match = {'score': 0}
    for sdn in sdn_list:
        score = fuzz.ratio(customer_name.upper(), sdn['name'].upper())
        if score > best_match['score']:
            best_match = {'score': score, 'sdn': sdn}
    
    if best_match['score'] >= 85:
        print(f"⚠️  匹配到SDN: {best_match['sdn']['name']} (分数: {best_match['score']})")
        return True
    else:
        print(f"✅ 未发现SDN匹配 (最高分: {best_match['score']})")
        return False

# 主程序
if __name__ == '__main__':
    print("🚀 OFAC筛查系统启动...")
    
    # 下载并解析
    download_ofac()
    sdn_list = parse_xml()
    
    # 测试筛查
    test_names = [
        "John DOE",
        "Jane Smith",
        "Your Customer Name"
    ]
    
    for name in test_names:
        print(f"\n筛查: {name}")
        screen(name, sdn_list)
    
    print("\n✅ 筛查完成！")
```

**运行**: 
```bash
python ofac_quick_start.py
```

---

📚 **详细文档**: 
- [OFAC_详细说明文档.md](./OFAC_详细说明文档.md) - 完整技术文档
- [AML_System_Solution.md](./AML_System_Solution.md) - AML系统方案

🔗 **官方资源**:
- OFAC官网: https://ofac.treasury.gov/
- SDN搜索: https://sanctionslist.ofac.treas.gov/

---

**最后更新**: 2025-10-15 | **版本**: v1.0

