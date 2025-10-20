#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OFAC 数据下载测试脚本
Test script for OFAC data download functionality
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.modules.ofac_downloader import OFACDownloader
from src.modules.ofac_validator import OFACValidator
from src.modules.ofac_parser_enhanced import OFACEnhancedXMLParser
from src.modules.ofac_loader_pg import OFACDataLoaderPG
from loguru import logger


def main():
    """主函数"""
    logger.info("=" * 80)
    logger.info("🚀 开始 OFAC 数据下载和导入流程")
    logger.info("=" * 80)
    
    # 1. 下载数据
    logger.info("\n步骤 1: 下载 OFAC 数据...")
    downloader = OFACDownloader()
    
    try:
        result = downloader.download_and_extract()
        
        if result and result['status'] == 'success':
            logger.info(f"✅ 下载成功!")
            logger.info(f"   文件名: {result['file_name']}")
            logger.info(f"   文件大小: {result['file_size'] / (1024*1024):.2f} MB")
            logger.info(f"   XML路径: {result['xml_path']}")
            logger.info(f"   MD5: {result['md5']}")
            
            xml_path = Path(result['xml_path'])
            
        else:
            logger.error("❌ 下载失败")
            return False
            
    except Exception as e:
        logger.error(f"❌ 下载过程出错: {e}")
        return False
    
    # 2. 验证数据
    logger.info("\n步骤 2: 验证 OFAC 数据...")
    validator = OFACValidator()
    
    try:
        # 严格验证：XSD + 记录数 + 必填字段（自动识别结构）
        results = validator.validate_all(xml_path, xsd_type='enhanced')
        if not results.get('overall_pass'):
            logger.error("❌ 数据验证未通过，终止后续流程")
            return False
        logger.info("✅ 数据验证全部通过")
            
    except Exception as e:
        logger.error(f"❌ 验证过程出错: {e}")
        return False
    
    # 3. 解析数据
    logger.info("\n步骤 3: 解析 OFAC 数据...")
    parser = OFACEnhancedXMLParser(xml_path)
    
    try:
        entries = parser.parse_all()
        
        logger.info(f"✅ 解析完成!")
        logger.info(f"   解析记录数: {len(entries)}")
        
        if entries:
            # 显示第一条记录示例
            first_entry = entries[0]
            logger.info(f"\n示例记录:")
            logger.info(f"   UID: {first_entry.uid}")
            logger.info(f"   姓名: {first_entry.first_name} {first_entry.last_name}")
            logger.info(f"   类型: {first_entry.sdn_type}")
            logger.info(f"   制裁项目: {', '.join(first_entry.programs[:3])}")
            logger.info(f"   别名数: {len(first_entry.aliases)}")
            logger.info(f"   地址数: {len(first_entry.addresses)}")
            
    except Exception as e:
        logger.error(f"❌ 解析过程出错: {e}")
        return False
    
    # 4. 入库数据
    logger.info("\n步骤 4: 导入数据到 PostgreSQL...")
    loader = OFACDataLoaderPG()
    
    try:
        loaded_count = loader.load_all_sdn_data(entries)
        
        logger.info(f"✅ 数据导入完成!")
        logger.info(f"   导入记录数: {loaded_count}")
        
    except Exception as e:
        logger.error(f"❌ 数据导入出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    logger.info("\n" + "=" * 80)
    logger.info("🎉 OFAC 数据下载和导入流程完成!")
    logger.info("=" * 80)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

