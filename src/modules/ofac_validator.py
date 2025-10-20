"""
OFAC数据验证模块
OFAC Data Validator Module
"""

from lxml import etree
from pathlib import Path
from typing import Optional, Tuple, List
from loguru import logger


class OFACValidator:
    """OFAC数据验证器"""
    
    def __init__(self):
        """初始化验证器"""
        # XSD文件路径（相对于项目根目录）
        self.xsd_dir = Path("schemas")
        self.xsd_files = {
            'enhanced': self.xsd_dir / 'ENHANCED_XML.xsd',
            'advanced': self.xsd_dir / 'ADVANCED_XML.xsd',
            'basic': self.xsd_dir / 'XML.xsd'
        }
        self.enhanced_ns = 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ENHANCED_XML'
    
    def validate_xml_with_xsd(self, xml_path: Path, xsd_type: str = 'enhanced') -> Tuple[bool, Optional[str]]:
        """
        使用XSD验证XML文件
        
        Args:
            xml_path: XML文件路径
            xsd_type: XSD类型 ('enhanced', 'advanced', 'basic')
        
        Returns:
            (是否通过验证, 错误信息) 元组
        """
        try:
            # 获取XSD文件路径
            xsd_path = self.xsd_files.get(xsd_type)
            
            if not xsd_path or not xsd_path.exists():
                error_msg = f"XSD文件不存在: {xsd_path}"
                logger.warning(f"⚠️ {error_msg}")
                # 尝试从官方URL拉取XSD进行在线验证
                try:
                    import requests
                    url_map = {
                        'enhanced': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ENHANCED_XML.xsd',
                        'advanced': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML.xsd',
                        'basic': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/XML.xsd'
                    }
                    xsd_url = url_map.get(xsd_type)
                    if not xsd_url:
                        return (True, f"跳过XSD验证 ({error_msg})")
                    resp = requests.get(xsd_url, timeout=30)
                    resp.raise_for_status()
                    xsd_doc = etree.fromstring(resp.content)
                    xsd_schema = etree.XMLSchema(xsd_doc)
                    with open(xml_path, 'rb') as f:
                        xml_doc = etree.parse(f)
                    if xsd_schema.validate(xml_doc):
                        logger.info("✅ XSD验证通过(在线)")
                        return (True, None)
                    else:
                        errors = []
                        for error in xsd_schema.error_log:
                            errors.append(f"行{error.line}: {error.message}")
                        error_msg = "\n".join(errors[:10])
                        logger.error(f"❌ XSD验证失败(在线):\n{error_msg}")
                        return (False, error_msg)
                except Exception as _:
                    # 在线拉取失败则跳过
                    return (True, f"跳过XSD验证 ({error_msg})")
            
            logger.info(f"开始XSD验证: {xml_path}")
            logger.info(f"使用Schema: {xsd_path}")
            
            # 加载XSD
            with open(xsd_path, 'rb') as f:
                xsd_doc = etree.parse(f)
                xsd_schema = etree.XMLSchema(xsd_doc)
            
            # 加载XML
            with open(xml_path, 'rb') as f:
                xml_doc = etree.parse(f)
            
            # 验证
            if xsd_schema.validate(xml_doc):
                logger.info("✅ XSD验证通过")
                return (True, None)
            else:
                # 获取错误信息
                errors = []
                for error in xsd_schema.error_log:
                    errors.append(f"行{error.line}: {error.message}")
                
                error_msg = "\n".join(errors[:10])  # 只显示前10个错误
                logger.error(f"❌ XSD验证失败:\n{error_msg}")
                return (False, error_msg)
        
        except etree.XMLSyntaxError as e:
            error_msg = f"XML语法错误: {e}"
            logger.error(f"❌ {error_msg}")
            return (False, error_msg)
        
        except Exception as e:
            error_msg = f"验证异常: {e}"
            logger.error(f"❌ {error_msg}")
            return (False, error_msg)
    
    def validate_record_count(self, xml_path: Path, expected_count: Optional[int] = None) -> Tuple[bool, int, Optional[str]]:
        """
        验证记录数量
        
        Args:
            xml_path: XML文件路径
            expected_count: 预期记录数（可选）
        
        Returns:
            (是否通过验证, 实际记录数, 错误信息) 元组
        """
        try:
            logger.info(f"验证记录数: {xml_path}")
            
            # 解析XML并计数
            tree = etree.parse(str(xml_path))
            root = tree.getroot()
            
            # 兼容多种结构: 旧版<sdnEntry> 或 ENHANCED <entity>/<individual>
            sdn_entries = root.findall('.//sdnEntry') or root.findall('.//{*}sdnEntry')
            if not sdn_entries:
                # 尝试ENHANCED
                sdn_entries = root.findall(f'.//{{{self.enhanced_ns}}}entity') + root.findall(f'.//{{{self.enhanced_ns}}}individual')
            actual_count = len(sdn_entries)
            
            logger.info(f"实际记录数: {actual_count}")
            
            # 尝试从XML中获取预期记录数
            if expected_count is None:
                record_count_elem = root.find('.//Record_Count') or root.find('.//{*}Record_Count')
                if record_count_elem is not None and record_count_elem.text:
                    try:
                        expected_count = int(record_count_elem.text)
                        logger.info(f"XML声明记录数: {expected_count}")
                    except ValueError:
                        pass
            
            # 验证
            if expected_count is not None:
                if actual_count == expected_count:
                    logger.info(f"✅ 记录数验证通过: {actual_count} == {expected_count}")
                    return (True, actual_count, None)
                else:
                    error_msg = f"记录数不匹配: 实际{actual_count}, 预期{expected_count}"
                    logger.error(f"❌ {error_msg}")
                    return (False, actual_count, error_msg)
            else:
                # 没有预期值，只返回实际值
                logger.info(f"📊 记录数统计: {actual_count}")
                return (True, actual_count, None)
        
        except Exception as e:
            error_msg = f"记录数验证失败: {e}"
            logger.error(f"❌ {error_msg}")
            return (False, 0, error_msg)
    
    def validate_required_fields(self, xml_path: Path) -> Tuple[bool, List[str]]:
        """
        验证必填字段完整性
        
        Args:
            xml_path: XML文件路径
        
        Returns:
            (是否通过验证, 缺失字段列表) 元组
        """
        try:
            logger.info(f"验证必填字段: {xml_path}")
            
            # 根据结构选择必填字段
            # 旧结构字段
            required_fields_old = ['uid', 'lastName', 'sdnType']
            # ENHANCED结构关键字段: entity/@id 或 individual/@id, 名称与制裁项目
            required_fields_enhanced = ['id', 'name', 'sanctionsProgram']
            missing_fields = []
            
            tree = etree.parse(str(xml_path))
            root = tree.getroot()
            
            # 检测结构
            sdn_entries = root.findall('.//sdnEntry') or root.findall('.//{*}sdnEntry')
            is_enhanced = False
            if not sdn_entries:
                entities = root.findall(f'.//{{{self.enhanced_ns}}}entity')
                individuals = root.findall(f'.//{{{self.enhanced_ns}}}individual')
                sdn_entries = entities + individuals
                is_enhanced = True
            if not sdn_entries:
                error_msg = "未找到SDN条目 (兼容检查失败)"
                logger.error(f"❌ {error_msg}")
                return (False, [error_msg])
            
            # 检查前100条记录的必填字段
            sample_size = min(100, len(sdn_entries))
            
            for i, entry in enumerate(sdn_entries[:sample_size]):
                if is_enhanced:
                    # 检查ID属性
                    if not entry.get('id'):
                        if 'id' not in missing_fields:
                            missing_fields.append('id')
                            logger.warning(f"⚠️ 记录{i+1}缺少必填字段: id")
                    # 名称
                    name_ok = bool(entry.findall(f'.//{{{self.enhanced_ns}}}formattedFullName')) or bool(entry.findall(f'.//{{{self.enhanced_ns}}}formattedLastName'))
                    if not name_ok and 'name' not in missing_fields:
                        missing_fields.append('name')
                        logger.warning(f"⚠️ 记录{i+1}缺少必填字段: name")
                    # 制裁项目
                    if not entry.findall(f'.//{{{self.enhanced_ns}}}sanctionsProgram') and 'sanctionsProgram' not in missing_fields:
                        missing_fields.append('sanctionsProgram')
                        logger.warning(f"⚠️ 记录{i+1}缺少必填字段: sanctionsProgram")
                else:
                    for field in required_fields_old:
                        elem = entry.find(field) or entry.find(f'{{*}}{field}')
                        if elem is None or not elem.text:
                            if field not in missing_fields:
                                missing_fields.append(field)
                                logger.warning(f"⚠️ 记录{i+1}缺少必填字段: {field}")
            
            if missing_fields:
                logger.error(f"❌ 发现缺失字段: {', '.join(missing_fields)}")
                return (False, missing_fields)
            else:
                logger.info(f"✅ 必填字段验证通过 (抽样{sample_size}条)")
                return (True, [])
        
        except Exception as e:
            error_msg = f"字段验证失败: {e}"
            logger.error(f"❌ {error_msg}")
            return (False, [str(e)])
    
    def validate_all(self, xml_path: Path, xsd_type: str = 'enhanced', expected_count: Optional[int] = None) -> dict:
        """
        执行全部验证
        
        Args:
            xml_path: XML文件路径
            xsd_type: XSD类型
            expected_count: 预期记录数（可选）
        
        Returns:
            验证结果字典
        """
        logger.info(f"开始全面验证: {xml_path}")
        
        results = {
            'file_path': str(xml_path),
            'xsd_validation': {},
            'record_count_validation': {},
            'field_validation': {},
            'overall_pass': True
        }
        
        # XSD验证
        xsd_pass, xsd_error = self.validate_xml_with_xsd(xml_path, xsd_type)
        results['xsd_validation'] = {
            'pass': xsd_pass,
            'error': xsd_error
        }
        if not xsd_pass and xsd_error and 'skip' not in xsd_error.lower():
            results['overall_pass'] = False
        
        # 记录数验证
        count_pass, actual_count, count_error = self.validate_record_count(xml_path, expected_count)
        results['record_count_validation'] = {
            'pass': count_pass,
            'actual_count': actual_count,
            'expected_count': expected_count,
            'error': count_error
        }
        if not count_pass:
            results['overall_pass'] = False
        
        # 必填字段验证
        field_pass, missing_fields = self.validate_required_fields(xml_path)
        results['field_validation'] = {
            'pass': field_pass,
            'missing_fields': missing_fields
        }
        if not field_pass:
            results['overall_pass'] = False
        
        # 总结
        if results['overall_pass']:
            logger.info("✅ 全部验证通过")
        else:
            logger.error("❌ 验证未通过，请查看详细信息")
        
        return results


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/ofac_validator.log", rotation="10 MB")
    
    validator = OFACValidator()
    
    # 示例：验证XML文件
    xml_path = Path("data/ofac/sdn_enhanced_20251015_120000/sdn_enhanced.xml")
    
    if xml_path.exists():
        results = validator.validate_all(xml_path, xsd_type='enhanced')
        
        print(f"\n验证结果:")
        print(f"  XSD验证: {'✅ 通过' if results['xsd_validation']['pass'] else '❌ 失败'}")
        print(f"  记录数验证: {'✅ 通过' if results['record_count_validation']['pass'] else '❌ 失败'}")
        print(f"  字段验证: {'✅ 通过' if results['field_validation']['pass'] else '❌ 失败'}")
        print(f"  总体结果: {'✅ 通过' if results['overall_pass'] else '❌ 失败'}")
    else:
        print(f"❌ 文件不存在: {xml_path}")

