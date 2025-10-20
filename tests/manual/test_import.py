#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OFAC 数据导入测试脚本（跳过下载，直接解析和入库）
"""

import sys
from pathlib import Path
from loguru import logger

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.modules.ofac_parser_enhanced import OFACEnhancedXMLParser
from src.modules.ofac_loader_pg import OFACDataLoaderPG


def main():
    """主函数"""
    logger.info("=" * 80)
    logger.info("🚀 开始 OFAC 数据解析和导入流程")
    logger.info("=" * 80)
    
    # 使用最新下载的XML文件（自动选择最新目录）
    ofac_dir = Path("data/ofac")
    candidates = sorted(ofac_dir.glob("sdn_enhanced_*/SDN_ENHANCED.XML"), key=lambda p: p.stat().st_mtime, reverse=True)
    xml_path = candidates[0] if candidates else Path("data/ofac/SDN_ENHANCED.XML")
    
    if not xml_path.exists():
        logger.error(f"❌ XML文件不存在: {xml_path}")
        return False
    
    logger.info(f"XML文件: {xml_path}")
    logger.info(f"文件大小: {xml_path.stat().st_size / (1024*1024):.2f} MB")
    
    # 1. 解析数据
    logger.info("\n步骤 1: 解析 OFAC ENHANCED XML 数据...")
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
        import traceback
        traceback.print_exc()
        return False
    
    # 2. 入库数据
    logger.info("\n步骤 2: 导入数据到 PostgreSQL...")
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
    logger.info("🎉 OFAC 数据解析和导入流程完成!")
    logger.info("=" * 80)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

