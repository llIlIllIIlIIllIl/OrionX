#!/usr/bin/env python3
"""
OFAC 每日自动导入脚本
串联 Enhanced/Advanced/Consolidated 三源数据导入，并生成审计报告
"""
import sys
from pathlib import Path
from datetime import datetime
from loguru import logger

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.modules.ofac_downloader import OFACDownloader
from src.modules.ofac_parser_enhanced import OFACEnhancedXMLParser
from src.modules.ofac_parser_advanced import OFACAdvancedXMLParser
from src.modules.ofac_loader_pg import OFACDataLoaderPG
from src.modules.ofac_validator import OFACValidator
from backend.database.connection import db_manager


def main():
    """主流程：下载 -> 验证 -> 解析 -> 入库 -> 审计"""
    logger.info("=" * 80)
    logger.info("开始 OFAC 每日自动导入流程")
    logger.info("=" * 80)
    
    start_time = datetime.now()
    results = {
        'sources': [],
        'total_entries': 0,
        'total_parties': 0,
        'errors': []
    }
    
    try:
        # 数据源配置
        sources = [
            {
                'name': 'SDN_ENHANCED',
                'url_key': 'SDN_ENHANCED.ZIP',
                'parser_class': OFACEnhancedXMLParser,
                'xml_file': 'SDN_ENHANCED.XML',
                'list_type': 'SDN'
            },
            {
                'name': 'SDN_ADVANCED',
                'url_key': 'SDN_ADVANCED.ZIP',
                'parser_class': OFACAdvancedXMLParser,
                'xml_file': 'SDN_ADVANCED.XML',
                'list_type': 'SDN'
            },
            {
                'name': 'CONSOLIDATED',
                'url_key': 'SDN_ENHANCED.ZIP',  # 使用同一文件，可根据实际调整
                'parser_class': OFACEnhancedXMLParser,
                'xml_file': 'CONSOLIDATED.XML',  # 如有独立文件
                'list_type': 'CONSOLIDATED'
            }
        ]
        
        downloader = OFACDownloader()
        validator = OFACValidator()
        loader = OFACDataLoaderPG()
        
        for source in sources:
            logger.info(f"\n{'='*60}")
            logger.info(f"处理数据源: {source['name']}")
            logger.info(f"{'='*60}")
            
            source_result = {
                'name': source['name'],
                'status': 'pending',
                'entries': 0,
                'parties': 0,
                'error': None
            }
            
            try:
                # 步骤1: 下载
                logger.info(f"[1/5] 下载 {source['name']}...")
                # 这里假设文件已下载到 data/full/ 目录
                data_dir = project_root / 'data' / 'full'
                xml_path = data_dir / source['xml_file']
                
                if not xml_path.exists():
                    logger.warning(f"文件不存在，跳过: {xml_path}")
                    source_result['status'] = 'skipped'
                    source_result['error'] = f"文件不存在: {xml_path}"
                    results['sources'].append(source_result)
                    continue
                
                # 步骤2: XSD 验证（可选）
                logger.info(f"[2/5] 验证 {source['name']}...")
                # validation_result = validator.validate_with_xsd(xml_path, schema_path)
                
                # 步骤3: 解析
                logger.info(f"[3/5] 解析 {source['name']}...")
                parser = source['parser_class'](xml_path)
                
                if source['name'] == 'SDN_ADVANCED':
                    entries = parser.get_parties()
                else:
                    entries = parser.parse_all()
                
                logger.info(f"解析完成: {len(entries)} 条记录")
                
                # 步骤4: 创建 publication 记录
                logger.info(f"[4/5] 创建 publication 记录...")
                pub_date = datetime.now()
                with db_manager.get_cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO ofac_publications (source_name, publication_date, record_count, uri, publisher)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (source_name, publication_date) DO UPDATE SET
                            record_count = EXCLUDED.record_count,
                            uri = EXCLUDED.uri
                        RETURNING id
                        """,
                        (source['name'], pub_date, len(entries), str(xml_path), 'OFAC')
                    )
                    pub_id = cur.fetchone()['id']
                
                logger.info(f"Publication ID: {pub_id}")
                
                # 步骤5: 入库
                logger.info(f"[5/5] 入库 {source['name']}...")
                if source['name'] == 'SDN_ADVANCED':
                    # Advanced 数据直接入 parties
                    ins_count = 0
                    with db_manager.get_cursor() as cur:
                        for entry in entries:
                            cur.execute(
                                """
                                INSERT INTO ofac_parties (party_type, primary_name, data_source, external_ref, list_type, publication_id, publication_date)
                                VALUES (%s,%s,%s,%s,%s,%s,%s)
                                ON CONFLICT (data_source, external_ref) DO UPDATE SET
                                    party_type=EXCLUDED.party_type,
                                    primary_name=EXCLUDED.primary_name,
                                    publication_id=EXCLUDED.publication_id,
                                    publication_date=EXCLUDED.publication_date,
                                    updated_at=CURRENT_TIMESTAMP
                                """,
                                (entry.get('party_type', 'unknown'), entry.get('primary_name', ''), 
                                 source['name'], entry.get('external_ref', ''), source['list_type'], pub_id, pub_date)
                            )
                            ins_count += 1
                    source_result['parties'] = ins_count
                else:
                    # Enhanced 数据入 sdn_entries + parties
                    entries_count = loader.load_sdn_entries(entries, pub_id, source['name'], source['list_type'])
                    parties_count = loader.sync_parties_from_sdn()
                    source_result['entries'] = entries_count
                    source_result['parties'] = parties_count
                
                source_result['status'] = 'success'
                logger.info(f"✅ {source['name']} 导入完成")
                
            except Exception as e:
                logger.error(f"❌ {source['name']} 导入失败: {e}")
                source_result['status'] = 'failed'
                source_result['error'] = str(e)
                results['errors'].append(f"{source['name']}: {e}")
            
            results['sources'].append(source_result)
            results['total_entries'] += source_result['entries']
            results['total_parties'] += source_result['parties']
        
        # 生成审计报告
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("\n" + "=" * 80)
        logger.info("导入流程完成")
        logger.info("=" * 80)
        logger.info(f"总耗时: {duration:.2f} 秒")
        logger.info(f"总条目: {results['total_entries']}")
        logger.info(f"总实体: {results['total_parties']}")
        
        # 生成审计 Markdown
        audit_file = project_root / 'docs' / f"OFAC_DAILY_IMPORT_{datetime.now().strftime('%Y%m%d')}.md"
        generate_audit_report(results, duration, audit_file)
        logger.info(f"审计报告已生成: {audit_file}")
        
        # 关闭数据库连接
        db_manager.close_all_connections()
        
        return 0 if not results['errors'] else 1
        
    except Exception as e:
        logger.error(f"流程异常终止: {e}")
        db_manager.close_all_connections()
        return 1


def generate_audit_report(results: dict, duration: float, output_path: Path):
    """生成审计报告 Markdown"""
    content = f"""# OFAC 每日导入审计报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**总耗时**: {duration:.2f} 秒

## 导入摘要

| 指标 | 数量 |
|------|------|
| 总条目数 | {results['total_entries']} |
| 总实体数 | {results['total_parties']} |
| 成功源数 | {sum(1 for s in results['sources'] if s['status'] == 'success')} |
| 失败源数 | {sum(1 for s in results['sources'] if s['status'] == 'failed')} |

## 数据源详情

"""
    for src in results['sources']:
        status_icon = "✅" if src['status'] == 'success' else "❌"
        content += f"""### {status_icon} {src['name']}

- **状态**: {src['status']}
- **条目数**: {src['entries']}
- **实体数**: {src['parties']}
"""
        if src['error']:
            content += f"- **错误**: {src['error']}\n"
        content += "\n"
    
    if results['errors']:
        content += "## 错误列表\n\n"
        for error in results['errors']:
            content += f"- {error}\n"
    
    output_path.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())

