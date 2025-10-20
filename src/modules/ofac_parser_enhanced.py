"""
OFAC ENHANCED XML 解析器
支持新的ENHANCED XML格式
"""

from pathlib import Path
from typing import List, Dict, Optional
from lxml import etree
from loguru import logger

from src.modules.ofac_parser import SDNEntry


class OFACEnhancedXMLParser:
    """OFAC ENHANCED XML 解析器"""
    
    # ENHANCED XML命名空间
    NAMESPACES = {
        'ns': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ENHANCED_XML'
    }
    
    def __init__(self, xml_path: Path):
        """
        初始化解析器
        
        Args:
            xml_path: ENHANCED XML文件路径
        """
        self.xml_path = Path(xml_path)
        self.tree = None
        self.root = None
        self._load_xml()
    
    def _load_xml(self):
        """加载XML文件"""
        try:
            parser = etree.XMLParser(remove_blank_text=True, huge_tree=True)
            self.tree = etree.parse(str(self.xml_path), parser)
            self.root = self.tree.getroot()
            logger.info(f"✅ ENHANCED XML文件加载成功: {self.xml_path}")
        except Exception as e:
            logger.error(f"❌ XML文件加载失败: {e}")
            raise
    
    def _get_text(self, element, xpath: str, default: str = "") -> str:
        """安全获取元素文本"""
        try:
            result = element.xpath(xpath, namespaces=self.NAMESPACES)
            if result and len(result) > 0:
                return result[0].text if hasattr(result[0], 'text') else str(result[0])
            return default
        except:
            return default
    
    def _get_attr(self, element, xpath: str, attr: str, default: str = "") -> str:
        """安全获取元素属性"""
        try:
            result = element.xpath(xpath, namespaces=self.NAMESPACES)
            if result and len(result) > 0:
                return result[0].get(attr, default)
            return default
        except:
            return default
    
    def parse_entity(self, entity_elem) -> SDNEntry:
        """
        解析 <entity> 元素
        
        Args:
            entity_elem: entity XML元素
            
        Returns:
            SDNEntry对象
        """
        # 创建空的SDNEntry所需的数据
        data = {
            'uid': entity_elem.get('id', ''),
            'first_name': None,
            'last_name': '',
            'title': None,
            'sdn_type': 'entity',
            'remarks': None,
            'programs': [],
            'aliases': [],
            'addresses': []
        }
        
        # 制裁项目
        programs = entity_elem.xpath('.//ns:sanctionsProgram', namespaces=self.NAMESPACES)
        data['programs'] = [p.text for p in programs if p.text]
        
        # 主要名称
        primary_name = entity_elem.xpath('.//ns:name[ns:isPrimary="true"]//ns:formattedFullName', 
                                         namespaces=self.NAMESPACES)
        if primary_name and primary_name[0].text:
            data['last_name'] = primary_name[0].text
        
        # 别名
        alias_names = entity_elem.xpath('.//ns:name[ns:isPrimary="false"]', namespaces=self.NAMESPACES)
        for alias in alias_names:
            alias_type = self._get_text(alias, './/ns:aliasType', 'A.K.A.')
            full_name = self._get_text(alias, './/ns:formattedFullName', '')
            if full_name:
                data['aliases'].append({
                    'uid': alias.get('id', ''),
                    'type': alias_type,
                    'category': 'strong',
                    'first_name': None,
                    'last_name': full_name
                })
        
        # 地址
        addresses = entity_elem.xpath('.//ns:address', namespaces=self.NAMESPACES)
        for addr in addresses:
            data['addresses'].append({
                'uid': addr.get('id', ''),
                'address1': self._get_text(addr, './/ns:addressLine1', ''),
                'address2': self._get_text(addr, './/ns:addressLine2', ''),
                'address3': self._get_text(addr, './/ns:addressLine3', ''),
                'city': self._get_text(addr, './/ns:city', ''),
                'state_province': self._get_text(addr, './/ns:stateOrProvince', ''),
                'postal_code': self._get_text(addr, './/ns:postalCode', ''),
                'country': self._get_text(addr, './/ns:country', '')
            })
        
        # 备注
        remarks = entity_elem.xpath('.//ns:remark', namespaces=self.NAMESPACES)
        if remarks:
            data['remarks'] = ' | '.join([r.text for r in remarks if r.text])
        
        return SDNEntry(**data)
    
    def parse_individual(self, individual_elem) -> SDNEntry:
        """
        解析 <individual> 元素
        
        Args:
            individual_elem: individual XML元素
            
        Returns:
            SDNEntry对象
        """
        # 创建空的SDNEntry所需的数据
        data = {
            'uid': individual_elem.get('id', ''),
            'first_name': None,
            'last_name': '',
            'title': None,
            'sdn_type': 'individual',
            'remarks': None,
            'programs': [],
            'aliases': [],
            'addresses': []
        }
        
        # 制裁项目
        programs = individual_elem.xpath('.//ns:sanctionsProgram', namespaces=self.NAMESPACES)
        data['programs'] = [p.text for p in programs if p.text]
        
        # 主要名称（个人可能有first name和last name）
        primary_name = individual_elem.xpath('.//ns:name[ns:isPrimary="true"]//ns:translation[ns:isPrimary="true"]', 
                                            namespaces=self.NAMESPACES)
        if primary_name:
            first = self._get_text(primary_name[0], './/ns:formattedFirstName', '')
            last = self._get_text(primary_name[0], './/ns:formattedLastName', '')
            data['first_name'] = first if first else None
            data['last_name'] = last if last else self._get_text(primary_name[0], './/ns:formattedFullName', '')
        
        # 别名
        alias_names = individual_elem.xpath('.//ns:name[ns:isPrimary="false"]', namespaces=self.NAMESPACES)
        for alias in alias_names:
            alias_type = self._get_text(alias, './/ns:aliasType', 'A.K.A.')
            first_name = self._get_text(alias, './/ns:formattedFirstName', '')
            last_name = self._get_text(alias, './/ns:formattedLastName', '')
            full_name = self._get_text(alias, './/ns:formattedFullName', '')
            
            data['aliases'].append({
                'uid': alias.get('id', ''),
                'type': alias_type,
                'category': 'strong',
                'first_name': first_name if first_name else None,
                'last_name': last_name if last_name else full_name
            })
        
        # 地址
        addresses = individual_elem.xpath('.//ns:address', namespaces=self.NAMESPACES)
        for addr in addresses:
            data['addresses'].append({
                'uid': addr.get('id', ''),
                'address1': self._get_text(addr, './/ns:addressLine1', ''),
                'address2': self._get_text(addr, './/ns:addressLine2', ''),
                'address3': self._get_text(addr, './/ns:addressLine3', ''),
                'city': self._get_text(addr, './/ns:city', ''),
                'state_province': self._get_text(addr, './/ns:stateOrProvince', ''),
                'postal_code': self._get_text(addr, './/ns:postalCode', ''),
                'country': self._get_text(addr, './/ns:country', '')
            })
        
        # 备注
        remarks = individual_elem.xpath('.//ns:remark', namespaces=self.NAMESPACES)
        if remarks:
            data['remarks'] = ' | '.join([r.text for r in remarks if r.text])
        
        return SDNEntry(**data)
    
    def parse_all(self) -> List[SDNEntry]:
        """
        解析所有SDN条目
        
        Returns:
            SDNEntry对象列表
        """
        logger.info("开始解析ENHANCED XML SDN条目...")
        entries = []
        
        # 解析所有 <entity> 元素
        entities = self.root.xpath('//ns:entity', namespaces=self.NAMESPACES)
        logger.info(f"找到 {len(entities)} 个 <entity> 条目")
        
        for entity in entities:
            try:
                entry = self.parse_entity(entity)
                entries.append(entry)
            except Exception as e:
                logger.error(f"解析entity失败: {e}")
                continue
        
        # 解析所有 <individual> 元素
        individuals = self.root.xpath('//ns:individual', namespaces=self.NAMESPACES)
        logger.info(f"找到 {len(individuals)} 个 <individual> 条目")
        
        for individual in individuals:
            try:
                entry = self.parse_individual(individual)
                entries.append(entry)
            except Exception as e:
                logger.error(f"解析individual失败: {e}")
                continue
        
        logger.info(f"✅ ENHANCED XML解析完成: {len(entries)} 条记录")
        return entries

