"""
OFAC数据解析模块
OFAC Data Parser Module
"""

from lxml import etree
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from loguru import logger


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
    aliases: List[Dict]
    addresses: List[Dict]
    # 扩展字段
    nationalities: List[Dict] = None
    citizenships: List[Dict] = None
    dates_of_birth: List[Dict] = None
    places_of_birth: List[Dict] = None
    id_list: List[Dict] = None  # 证件信息
    vessel_info: Optional[Dict] = None  # 船舶信息
    
    def __post_init__(self):
        """初始化默认值"""
        if self.nationalities is None:
            self.nationalities = []
        if self.citizenships is None:
            self.citizenships = []
        if self.dates_of_birth is None:
            self.dates_of_birth = []
        if self.places_of_birth is None:
            self.places_of_birth = []
        if self.id_list is None:
            self.id_list = []


class OFACXMLParser:
    """OFAC XML解析器"""
    
    def __init__(self, xml_path: str):
        """
        初始化解析器
        
        Args:
            xml_path: XML文件路径
        """
        self.xml_path = Path(xml_path)
        self.tree = None
        self.root = None
        
        # XML命名空间
        self.ns = {
            'ofac': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML'
        }
        
        self._load_xml()
    
    def _load_xml(self):
        """加载XML文件"""
        try:
            self.tree = etree.parse(str(self.xml_path))
            self.root = self.tree.getroot()
            logger.info(f"✅ XML文件加载成功: {self.xml_path}")
        except etree.XMLSyntaxError as e:
            logger.error(f"❌ XML语法错误: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ XML加载失败: {e}")
            raise
    
    def get_publish_info(self) -> Dict:
        """
        获取发布信息
        
        Returns:
            发布信息字典
        """
        pub_info = {}
        
        try:
            pub_date = self.root.find('.//Publish_Date')
            if pub_date is not None:
                pub_info['publish_date'] = pub_date.text
            
            record_count = self.root.find('.//Record_Count')
            if record_count is not None:
                pub_info['record_count'] = int(record_count.text)
            
            logger.info(f"发布信息: {pub_info}")
            return pub_info
            
        except Exception as e:
            logger.error(f"❌ 获取发布信息失败: {e}")
            return {}
    
    def parse_entry(self, sdn_entry) -> Optional[SDNEntry]:
        """
        解析单个SDN条目
        
        Args:
            sdn_entry: XML元素
        
        Returns:
            SDNEntry对象
        """
        try:
            # 基础字段
            uid = self._get_text(sdn_entry, 'uid')
            if not uid:
                logger.warning("跳过无UID的条目")
                return None
            
            entry = SDNEntry(
                uid=int(uid),
                first_name=self._get_text(sdn_entry, 'firstName'),
                last_name=self._get_text(sdn_entry, 'lastName') or '',
                title=self._get_text(sdn_entry, 'title'),
                sdn_type=self._get_text(sdn_entry, 'sdnType') or 'Unknown',
                remarks=self._get_text(sdn_entry, 'remarks'),
                programs=self._parse_programs(sdn_entry),
                aliases=self._parse_aliases(sdn_entry),
                addresses=self._parse_addresses(sdn_entry),
                nationalities=self._parse_nationalities(sdn_entry),
                citizenships=self._parse_citizenships(sdn_entry),
                dates_of_birth=self._parse_dates_of_birth(sdn_entry),
                places_of_birth=self._parse_places_of_birth(sdn_entry),
                id_list=self._parse_id_list(sdn_entry),
                vessel_info=self._parse_vessel_info(sdn_entry)
            )
            
            return entry
            
        except Exception as e:
            logger.error(f"❌ 解析条目失败: {e}")
            return None
    
    def _parse_programs(self, sdn_entry) -> List[str]:
        """解析制裁项目"""
        programs = []
        program_list = sdn_entry.find('.//programList')
        
        if program_list is not None:
            for program in program_list.findall('.//program'):
                if program.text:
                    programs.append(program.text)
        
        return programs
    
    def _parse_aliases(self, sdn_entry) -> List[Dict]:
        """解析别名"""
        aliases = []
        aka_list = sdn_entry.find('.//akaList')
        
        if aka_list is not None:
            for aka in aka_list.findall('.//aka'):
                alias = {
                    'type': self._get_text(aka, 'type'),
                    'category': self._get_text(aka, 'category'),
                    'first_name': self._get_text(aka, 'firstName'),
                    'last_name': self._get_text(aka, 'lastName')
                }
                aliases.append(alias)
        
        return aliases
    
    def _parse_addresses(self, sdn_entry) -> List[Dict]:
        """解析地址"""
        addresses = []
        address_list = sdn_entry.find('.//addressList')
        
        if address_list is not None:
            for addr in address_list.findall('.//address'):
                address = {
                    'uid': self._get_text(addr, 'uid'),
                    'address1': self._get_text(addr, 'address1'),
                    'address2': self._get_text(addr, 'address2'),
                    'address3': self._get_text(addr, 'address3'),
                    'city': self._get_text(addr, 'city'),
                    'state_or_province': self._get_text(addr, 'stateOrProvince'),
                    'postal_code': self._get_text(addr, 'postalCode'),
                    'country': self._get_text(addr, 'country')
                }
                addresses.append(address)
        
        return addresses
    
    def _parse_nationalities(self, sdn_entry) -> List[Dict]:
        """解析国籍信息"""
        nationalities = []
        nationality_list = sdn_entry.find('.//nationalityList')
        
        if nationality_list is not None:
            for nat in nationality_list.findall('.//nationality'):
                nationality = {
                    'uid': self._get_text(nat, 'uid'),
                    'country': self._get_text(nat, 'country'),
                    'main_entry': self._get_text(nat, 'mainEntry')
                }
                nationalities.append(nationality)
        
        return nationalities
    
    def _parse_citizenships(self, sdn_entry) -> List[Dict]:
        """解析公民身份信息"""
        citizenships = []
        citizenship_list = sdn_entry.find('.//citizenshipList')
        
        if citizenship_list is not None:
            for cit in citizenship_list.findall('.//citizenship'):
                citizenship = {
                    'uid': self._get_text(cit, 'uid'),
                    'country': self._get_text(cit, 'country'),
                    'main_entry': self._get_text(cit, 'mainEntry')
                }
                citizenships.append(citizenship)
        
        return citizenships
    
    def _parse_dates_of_birth(self, sdn_entry) -> List[Dict]:
        """解析出生日期"""
        dates_of_birth = []
        dob_list = sdn_entry.find('.//dateOfBirthList')
        
        if dob_list is not None:
            for dob in dob_list.findall('.//dateOfBirthItem'):
                date_of_birth = {
                    'uid': self._get_text(dob, 'uid'),
                    'date_of_birth': self._get_text(dob, 'dateOfBirth'),
                    'main_entry': self._get_text(dob, 'mainEntry')
                }
                dates_of_birth.append(date_of_birth)
        
        return dates_of_birth
    
    def _parse_places_of_birth(self, sdn_entry) -> List[Dict]:
        """解析出生地"""
        places_of_birth = []
        pob_list = sdn_entry.find('.//placeOfBirthList')
        
        if pob_list is not None:
            for pob in pob_list.findall('.//placeOfBirthItem'):
                place_of_birth = {
                    'uid': self._get_text(pob, 'uid'),
                    'place_of_birth': self._get_text(pob, 'placeOfBirth'),
                    'main_entry': self._get_text(pob, 'mainEntry')
                }
                places_of_birth.append(place_of_birth)
        
        return places_of_birth
    
    def _parse_id_list(self, sdn_entry) -> List[Dict]:
        """解析证件信息"""
        id_list = []
        ids = sdn_entry.find('.//idList')
        
        if ids is not None:
            for id_item in ids.findall('.//id'):
                identification = {
                    'uid': self._get_text(id_item, 'uid'),
                    'id_type': self._get_text(id_item, 'idType'),
                    'id_number': self._get_text(id_item, 'idNumber'),
                    'id_country': self._get_text(id_item, 'idCountry'),
                    'issue_date': self._get_text(id_item, 'issueDate'),
                    'expiration_date': self._get_text(id_item, 'expirationDate')
                }
                id_list.append(identification)
        
        return id_list
    
    def _parse_vessel_info(self, sdn_entry) -> Optional[Dict]:
        """解析船舶信息"""
        vessel_info = sdn_entry.find('.//vesselInfo')
        
        if vessel_info is not None:
            return {
                'call_sign': self._get_text(vessel_info, 'callSign'),
                'vessel_type': self._get_text(vessel_info, 'vesselType'),
                'vessel_flag': self._get_text(vessel_info, 'vesselFlag'),
                'vessel_owner': self._get_text(vessel_info, 'vesselOwner'),
                'tonnage': self._get_text(vessel_info, 'tonnage'),
                'gross_registered_tonnage': self._get_text(vessel_info, 'grossRegisteredTonnage')
            }
        
        return None
    
    def _get_text(self, element, tag: str) -> Optional[str]:
        """安全获取元素文本"""
        child = element.find(tag)
        if child is not None and child.text:
            text = child.text.strip()
            # OFAC使用 -0- 表示null
            if text == '-0-':
                return None
            return text
        return None
    
    def parse_all(self) -> List[SDNEntry]:
        """
        解析所有SDN条目
        
        Returns:
            SDNEntry列表
        """
        entries = []
        
        logger.info("开始解析SDN条目...")
        
        for sdn_entry in self.root.findall('.//sdnEntry'):
            entry = self.parse_entry(sdn_entry)
            if entry:
                entries.append(entry)
        
        logger.info(f"✅ 解析完成: {len(entries)} 条记录")
        
        return entries


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/ofac_parser.log", rotation="10 MB")
    
    parser = OFACXMLParser("data/ofac/sdn_enhanced.xml")
    
    # 获取发布信息
    pub_info = parser.get_publish_info()
    print(f"发布信息: {pub_info}")
    
    # 解析所有条目
    entries = parser.parse_all()
    
    # 显示前3条详细信息
    for entry in entries[:3]:
        print(f"\n{'='*60}")
        print(f"UID: {entry.uid}")
        print(f"姓名: {entry.first_name} {entry.last_name}")
        print(f"类型: {entry.sdn_type}")
        print(f"项目: {', '.join(entry.programs)}")
        
        if entry.nationalities:
            print(f"国籍: {[n['country'] for n in entry.nationalities]}")
        
        if entry.dates_of_birth:
            print(f"出生日期: {[d['date_of_birth'] for d in entry.dates_of_birth]}")
        
        if entry.id_list:
            print(f"证件数量: {len(entry.id_list)}")
            for id_info in entry.id_list[:2]:
                print(f"  - {id_info['id_type']}: {id_info['id_number']}")
        
        if entry.addresses:
            print(f"地址数量: {len(entry.addresses)}")

