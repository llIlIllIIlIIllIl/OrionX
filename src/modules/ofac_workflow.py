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
from src.modules.ofac_loader import OFACDataLoader


class OFACWorkflow:
    """OFAC完整工作流"""
    
    def __init__(self):
        """初始化工作流"""
        self.downloader = OFACDownloader()
        self.validator = OFACValidator()
        self.loader = OFACDataLoader()
    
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
            
            # 步骤3: 加载数据
            logger.info("\n💾 步骤 3/5: 加载数据到数据库...")
            
            load_success = self.loader.load_from_xml(xml_path)
            
            if not load_success:
                workflow_result['error'] = "数据加载失败"
                workflow_result['steps']['load'] = {'status': 'failed'}
                return workflow_result
            
            workflow_result['steps']['load'] = {'status': 'success'}
            logger.info("✅ 数据加载成功")
            
            # 步骤4: 统计
            logger.info("\n📊 步骤 4/5: 生成统计信息...")
            
            stats = self.loader.get_statistics()
            workflow_result['steps']['statistics'] = stats
            
            logger.info(f"✅ SDN条目: {stats.get('total_entries', 0)}")
            logger.info(f"✅ 别名: {stats.get('total_aliases', 0)}")
            logger.info(f"✅ 地址: {stats.get('total_addresses', 0)}")
            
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

