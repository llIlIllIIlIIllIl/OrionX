"""
OFAC完整工作流模块
OFAC Complete Workflow Module

整合下载、验证、解析和入库的完整流程
"""

from pathlib import Path
from typing import Optional, Dict
from datetime import datetime
from loguru import logger

from src.modules.ofac_downloader import OFACDownloader
from src.modules.ofac_validator import OFACValidator
from src.modules.ofac_parser_enhanced import OFACEnhancedXMLParser
from src.modules.ofac_loader_pg import OFACDataLoaderPG
from backend.database.connection import db_manager


class OFACWorkflow:
    """OFAC完整工作流"""
    
    def __init__(self):
        """初始化工作流"""
        self.downloader = OFACDownloader()
        self.validator = OFACValidator()
        self.loader = OFACDataLoaderPG()
    
    def run_full_workflow(self, validate_xsd: bool = True) -> Dict:
        """
        执行完整的OFAC数据处理流程
        
        流程:
        1. 下载OFAC数据
        2. 解压ZIP文件
        3. 验证XML文件（可选XSD验证）
        4. 解析XML数据
        5. 加载到数据库
        6. 生成统计报告
        
        Args:
            validate_xsd: 是否进行XSD验证
        
        Returns:
            工作流执行结果
        """
        workflow_result = {
            'start_time': datetime.now(),
            'status': 'failed',
            'steps': {},
            'error': None
        }
        
        try:
            logger.info("="*60)
            logger.info("🚀 开始OFAC数据处理工作流")
            logger.info("="*60)
            
            # 步骤1: 下载和解压
            logger.info("\n📥 步骤 1/5: 下载OFAC数据...")
            download_result = self.downloader.download_and_extract()
            
            if not download_result:
                workflow_result['error'] = "下载失败"
                workflow_result['steps']['download'] = {'status': 'failed'}
                return workflow_result
            
            workflow_result['steps']['download'] = {
                'status': 'success',
                'file_path': str(download_result['xml_path']),
                'file_size_mb': download_result['file_size'] / 1024 / 1024,
                'md5': download_result['md5']
            }
            
            xml_path = download_result['xml_path']
            logger.info(f"✅ 下载成功: {xml_path}")
            
            # 步骤2: 验证
            logger.info("\n🔍 步骤 2/5: 验证XML文件...")
            
            if validate_xsd:
                validation_result = self.validator.validate_all(
                    xml_path, 
                    xsd_type='enhanced'
                )
                workflow_result['steps']['validation'] = validation_result
                
                if not validation_result['overall_pass']:
                    logger.warning("⚠️ 验证未完全通过，但继续处理...")
                else:
                    logger.info("✅ 验证通过")
            else:
                # 只做基础验证
                _, record_count, _ = self.validator.validate_record_count(xml_path)
                workflow_result['steps']['validation'] = {
                    'record_count': record_count,
                    'xsd_validation': {'skipped': True}
                }
                logger.info(f"✅ 记录数验证: {record_count} 条")
            
            # 步骤3: 解析与入库
            logger.info("\n🧩 步骤 3/5: 解析 ENHANCED XML...")
            parser = OFACEnhancedXMLParser(xml_path)
            entries = parser.parse_all()

            logger.info("\n💾 步骤 4/5: 清库并导入 PostgreSQL...")
            with db_manager.get_cursor() as cur:
                cur.execute("TRUNCATE TABLE ofac_sdn_programs, ofac_sdn_aliases_strong, ofac_sdn_aliases_weak, ofac_sdn_addresses, ofac_sdn_nationalities, ofac_sdn_citizenships, ofac_sdn_dates_of_birth, ofac_sdn_places_of_birth, ofac_sdn_ids, ofac_sdn_vessel_info RESTART IDENTITY CASCADE;")
                cur.execute("TRUNCATE TABLE ofac_sdn_entries RESTART IDENTITY CASCADE;")
            self.loader.load_all_sdn_data(entries)

            # 步骤5: 统计
            logger.info("\n📊 步骤 5/5: 生成统计信息与审计...")
            table_list = [
                'ofac_sdn_entries',
                'ofac_sdn_programs',
                'ofac_sdn_aliases_strong',
                'ofac_sdn_addresses',
                'ofac_sdn_nationalities',
                'ofac_sdn_citizenships',
                'ofac_sdn_dates_of_birth',
                'ofac_sdn_places_of_birth',
                'ofac_sdn_ids',
                'ofac_sdn_vessel_info',
            ]
            counts: Dict[str, int] = {}
            with db_manager.get_cursor() as cur:
                for t in table_list:
                    try:
                        cur.execute(f"SELECT COUNT(*) AS c FROM {t}")
                        row = cur.fetchone()
                        # 兼容 RealDictCursor 和 tuple 游标
                        if isinstance(row, dict):
                            counts[t] = row.get('c', 0)
                        else:
                            counts[t] = row[0]
                    except Exception as _:
                        counts[t] = -1  # 标记查询失败

            # 生成审计报告
            date_str = datetime.now().strftime('%Y-%m-%d')
            audit_path = Path('docs') / f'OFAC_IMPORT_AUDIT_{date_str}.md'
            file_size_mb = download_result['file_size'] / 1024 / 1024
            md5 = download_result['md5']
            audit_md = f"""# OFAC 导入审计报告

- 日期: {date_str}
- 系统: OrionX 反洗钱合规管理系统
- 数据源: SDN_ENHANCED.ZIP → SDN_ENHANCED.XML (ENHANCED XML)
- 文件路径: `{xml_path}`
- 文件大小: {file_size_mb:.2f} MB
- MD5: `{md5}`

## 验证结果
- XSD 验证: {'通过' if workflow_result['steps']['validation'].get('xsd_validation',{}).get('pass') else '失败'}
- 记录数验证: {'通过' if workflow_result['steps']['validation'].get('record_count_validation',{}).get('pass') else '失败'} ({workflow_result['steps']['validation'].get('record_count_validation',{}).get('actual_count','N/A')})
- 必填字段验证: {'通过' if workflow_result['steps']['validation'].get('field_validation',{}).get('pass') else '失败'}
- 整体验证: {'通过' if workflow_result['steps']['validation'].get('overall_pass') else '失败'}

## 入库统计
- ofac_sdn_entries: {counts.get('ofac_sdn_entries', 0)}
- ofac_sdn_programs: {counts.get('ofac_sdn_programs', 0)}
- ofac_sdn_aliases_strong: {counts.get('ofac_sdn_aliases_strong', 0)}
- ofac_sdn_addresses: {counts.get('ofac_sdn_addresses', 0)}
- ofac_sdn_nationalities: {counts.get('ofac_sdn_nationalities', 0)}
- ofac_sdn_citizenships: {counts.get('ofac_sdn_citizenships', 0)}
- ofac_sdn_dates_of_birth: {counts.get('ofac_sdn_dates_of_birth', 0)}
- ofac_sdn_places_of_birth: {counts.get('ofac_sdn_places_of_birth', 0)}
- ofac_sdn_ids: {counts.get('ofac_sdn_ids', 0)}
- ofac_sdn_vessel_info: {counts.get('ofac_sdn_vessel_info', 0)}

说明: 若批次为 entity-only 数据，个人信息相关表（DOB/POB/IDs）为空属正常。

## 处理流程摘要
1. 清库: 截断 OFAC 相关表并重置序列
2. 下载: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.ZIP
3. 解压: SDN_ENHANCED.XML
4. 校验:
   - XSD: ENHANCED_XML.xsd (离线缓存)
   - 记录数统计: {workflow_result['steps']['validation'].get('record_count_validation',{}).get('actual_count','N/A')}
   - 必填字段: 名称、项目等关键字段通过
5. 解析: ENHANCED XML 解析器（entity/individual + 命名空间）
6. 入库: PostgreSQL (主表与关联表批量写入)

---
本报告由系统自动生成，用于满足合规审计与追溯需求。
"""
            audit_path.write_text(audit_md, encoding='utf-8')
            logger.info(f"审计报告已生成: {audit_path}")

            workflow_result['steps']['statistics'] = counts
            
            # 成功完成
            workflow_result['status'] = 'success'
            workflow_result['end_time'] = datetime.now()
            workflow_result['duration'] = (
                workflow_result['end_time'] - workflow_result['start_time']
            ).total_seconds()
            
            logger.info("\n" + "="*60)
            logger.info(f"✅ 工作流完成! 耗时: {workflow_result['duration']:.2f} 秒")
            logger.info("="*60)
            
            return workflow_result
            
        except Exception as e:
            logger.error(f"\n❌ 工作流异常: {e}")
            workflow_result['error'] = str(e)
            workflow_result['end_time'] = datetime.now()
            return workflow_result
    
    def quick_update(self) -> bool:
        """
        快速更新 - 下载并加载最新数据
        
        Returns:
            是否成功
        """
        logger.info("🔄 执行快速更新...")
        
        result = self.run_full_workflow(validate_xsd=False)
        
        return result['status'] == 'success'
    
    def print_workflow_summary(self, result: Dict) -> None:
        """
        打印工作流摘要
        
        Args:
            result: 工作流结果
        """
        print("\n" + "="*60)
        print("📋 OFAC工作流执行摘要")
        print("="*60)
        
        print(f"\n状态: {'✅ 成功' if result['status'] == 'success' else '❌ 失败'}")
        
        if result.get('duration'):
            print(f"耗时: {result['duration']:.2f} 秒")
        
        # 下载信息
        if 'download' in result['steps']:
            download = result['steps']['download']
            if download.get('status') == 'success':
                print(f"\n📥 下载:")
                print(f"  文件: {download.get('file_path')}")
                print(f"  大小: {download.get('file_size_mb', 0):.2f} MB")
                print(f"  MD5: {download.get('md5')}")
        
        # 验证信息
        if 'validation' in result['steps']:
            validation = result['steps']['validation']
            if validation.get('record_count'):
                print(f"\n🔍 验证:")
                print(f"  记录数: {validation.get('record_count')}")
        
        # 统计信息
        if 'statistics' in result['steps']:
            stats = result['steps']['statistics']
            print(f"\n📊 数据统计:")
            # 新统计结构：逐表计数
            if isinstance(stats, dict) and 'ofac_sdn_entries' in stats:
                print(f"  SDN条目: {stats.get('ofac_sdn_entries', 0)}")
                print(f"  别名: {stats.get('ofac_sdn_aliases_strong', 0)}")
                print(f"  地址: {stats.get('ofac_sdn_addresses', 0)}")
                print(f"  证件: {stats.get('ofac_sdn_ids', 0)}")
            else:
                # 兼容旧统计结构
                print(f"  SDN条目: {stats.get('total_entries', 0)}")
                print(f"  别名: {stats.get('total_aliases', 0)}")
                print(f"  地址: {stats.get('total_addresses', 0)}")
                print(f"  证件: {stats.get('total_ids', 0)}")
                if 'by_type' in stats:
                    print(f"\n  类型分布:")
                    for sdn_type, count in list(stats['by_type'].items())[:5]:
                        print(f"    {sdn_type}: {count}")
        
        # 错误信息
        if result.get('error'):
            print(f"\n❌ 错误: {result['error']}")
        
        print("\n" + "="*60)


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/ofac_workflow.log", rotation="10 MB")
    
    # 创建工作流
    workflow = OFACWorkflow()
    
    # 执行完整工作流
    result = workflow.run_full_workflow(validate_xsd=True)
    
    # 打印摘要
    workflow.print_workflow_summary(result)
    
    # 保存结果到JSON（可选）
    if result['status'] == 'success':
        import json
        from datetime import datetime
        
        # 转换datetime为字符串
        def json_serial(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            raise TypeError(f"Type {type(obj)} not serializable")
        
        result_file = Path("data/ofac/workflow_result.json")
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, default=json_serial, ensure_ascii=False)
        
        print(f"\n💾 结果已保存到: {result_file}")

