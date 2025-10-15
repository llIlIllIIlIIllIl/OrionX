"""
OFAC数据入库模块
OFAC Data Loader Module
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
from loguru import logger

# NOTE: This module is legacy code for DuckDB
# New implementation uses PostgreSQL via backend.database.connection
from backend.database.connection import db_manager
from src.modules.ofac_parser import SDNEntry, OFACXMLParser


class OFACDataLoader:
    """OFAC数据加载器 - 将解析数据存入DuckDB"""
    
    def __init__(self):
        """初始化加载器"""
        self.batch_size = 1000  # 批量插入大小
    
    def load_sdn_entries(self, entries: List[SDNEntry]) -> bool:
        """
        加载SDN条目到数据库
        
        Args:
            entries: SDN条目列表
        
        Returns:
            是否成功
        """
        try:
            logger.info(f"开始加载{len(entries)}条SDN记录...")
            
            with db_manager.get_duckdb_connection() as conn:
                # 清空现有数据（可选）
                # conn.execute("DELETE FROM ofac_sdn_entries")
                
                # 批量插入主表
                for i in range(0, len(entries), self.batch_size):
                    batch = entries[i:i + self.batch_size]
                    self._insert_sdn_batch(conn, batch)
                    logger.info(f"已加载 {min(i + self.batch_size, len(entries))}/{len(entries)} 条记录")
            
            logger.info("✅ SDN条目加载完成")
            return True
            
        except Exception as e:
            logger.error(f"❌ 加载失败: {e}")
            return False
    
    def _insert_sdn_batch(self, conn, batch: List[SDNEntry]) -> None:
        """
        批量插入SDN主表和关联表
        
        Args:
            conn: 数据库连接
            batch: SDN条目批次
        """
        # 1. 插入主表
        main_data = []
        for entry in batch:
            main_data.append((
                entry.uid,
                entry.first_name,
                entry.last_name,
                entry.title,
                entry.sdn_type,
                entry.remarks,
                datetime.now(),
                datetime.now()
            ))
        
        conn.executemany("""
            INSERT OR REPLACE INTO ofac_sdn_entries 
            (uid, first_name, last_name, title, sdn_type, remarks, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, main_data)
        
        # 2. 插入制裁项目
        for entry in batch:
            if entry.programs:
                self._insert_programs(conn, entry.uid, entry.programs)
        
        # 3. 插入别名
        for entry in batch:
            if entry.aliases:
                self._insert_aliases(conn, entry.uid, entry.aliases)
        
        # 4. 插入地址
        for entry in batch:
            if entry.addresses:
                self._insert_addresses(conn, entry.uid, entry.addresses)
        
        # 5. 插入国籍
        for entry in batch:
            if entry.nationalities:
                self._insert_nationalities(conn, entry.uid, entry.nationalities)
        
        # 6. 插入公民身份
        for entry in batch:
            if entry.citizenships:
                self._insert_citizenships(conn, entry.uid, entry.citizenships)
        
        # 7. 插入出生日期
        for entry in batch:
            if entry.dates_of_birth:
                self._insert_dates_of_birth(conn, entry.uid, entry.dates_of_birth)
        
        # 8. 插入出生地
        for entry in batch:
            if entry.places_of_birth:
                self._insert_places_of_birth(conn, entry.uid, entry.places_of_birth)
        
        # 9. 插入证件信息
        for entry in batch:
            if entry.id_list:
                self._insert_id_list(conn, entry.uid, entry.id_list)
        
        # 10. 插入船舶信息
        for entry in batch:
            if entry.vessel_info:
                self._insert_vessel_info(conn, entry.uid, entry.vessel_info)
    
    def _insert_programs(self, conn, sdn_uid: int, programs: List[str]) -> None:
        """插入制裁项目"""
        data = [(sdn_uid, program) for program in programs]
        conn.executemany("""
            INSERT INTO ofac_sdn_programs (sdn_uid, program_code)
            VALUES (?, ?)
        """, data)
    
    def _insert_aliases(self, conn, sdn_uid: int, aliases: List[dict]) -> None:
        """插入别名"""
        data = []
        for alias in aliases:
            data.append((
                alias.get('uid'),
                sdn_uid,
                alias.get('type'),
                alias.get('category'),
                alias.get('first_name'),
                alias.get('last_name')
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_aliases 
            (uid, sdn_uid, alias_type, category, first_name, last_name)
            VALUES (?, ?, ?, ?, ?, ?)
        """, data)
    
    def _insert_addresses(self, conn, sdn_uid: int, addresses: List[dict]) -> None:
        """插入地址"""
        data = []
        for addr in addresses:
            data.append((
                addr.get('uid'),
                sdn_uid,
                addr.get('address1'),
                addr.get('address2'),
                addr.get('address3'),
                addr.get('city'),
                addr.get('state_or_province'),
                addr.get('postal_code'),
                addr.get('country')
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_addresses 
            (uid, sdn_uid, address1, address2, address3, city, state_or_province, postal_code, country)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
    
    def _insert_nationalities(self, conn, sdn_uid: int, nationalities: List[dict]) -> None:
        """插入国籍"""
        data = []
        for nat in nationalities:
            data.append((
                nat.get('uid'),
                sdn_uid,
                nat.get('country'),
                nat.get('main_entry') == 'true'
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_nationalities 
            (uid, sdn_uid, country, main_entry)
            VALUES (?, ?, ?, ?)
        """, data)
    
    def _insert_citizenships(self, conn, sdn_uid: int, citizenships: List[dict]) -> None:
        """插入公民身份"""
        data = []
        for cit in citizenships:
            data.append((
                cit.get('uid'),
                sdn_uid,
                cit.get('country'),
                cit.get('main_entry') == 'true'
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_citizenships 
            (uid, sdn_uid, country, main_entry)
            VALUES (?, ?, ?, ?)
        """, data)
    
    def _insert_dates_of_birth(self, conn, sdn_uid: int, dates: List[dict]) -> None:
        """插入出生日期"""
        data = []
        for dob in dates:
            data.append((
                dob.get('uid'),
                sdn_uid,
                dob.get('date_of_birth'),
                dob.get('main_entry') == 'true'
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_dates_of_birth 
            (uid, sdn_uid, date_of_birth, main_entry)
            VALUES (?, ?, ?, ?)
        """, data)
    
    def _insert_places_of_birth(self, conn, sdn_uid: int, places: List[dict]) -> None:
        """插入出生地"""
        data = []
        for pob in places:
            data.append((
                pob.get('uid'),
                sdn_uid,
                pob.get('place_of_birth'),
                pob.get('main_entry') == 'true'
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_places_of_birth 
            (uid, sdn_uid, place_of_birth, main_entry)
            VALUES (?, ?, ?, ?)
        """, data)
    
    def _insert_id_list(self, conn, sdn_uid: int, id_list: List[dict]) -> None:
        """插入证件信息"""
        data = []
        for id_info in id_list:
            data.append((
                id_info.get('uid'),
                sdn_uid,
                id_info.get('id_type'),
                id_info.get('id_number'),
                id_info.get('id_country'),
                id_info.get('issue_date'),
                id_info.get('expiration_date')
            ))
        
        conn.executemany("""
            INSERT INTO ofac_sdn_ids 
            (uid, sdn_uid, id_type, id_number, id_country, issue_date, expiration_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, data)
    
    def _insert_vessel_info(self, conn, sdn_uid: int, vessel_info: dict) -> None:
        """插入船舶信息"""
        conn.execute("""
            INSERT INTO ofac_sdn_vessel_info 
            (sdn_uid, call_sign, vessel_type, vessel_flag, vessel_owner, tonnage, gross_registered_tonnage)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            sdn_uid,
            vessel_info.get('call_sign'),
            vessel_info.get('vessel_type'),
            vessel_info.get('vessel_flag'),
            vessel_info.get('vessel_owner'),
            vessel_info.get('tonnage'),
            vessel_info.get('gross_registered_tonnage')
        ))
    
    def load_from_xml(self, xml_path: Path) -> bool:
        """
        从XML文件加载数据
        
        Args:
            xml_path: XML文件路径
        
        Returns:
            是否成功
        """
        try:
            logger.info(f"开始从XML加载数据: {xml_path}")
            
            # 1. 解析XML
            parser = OFACXMLParser(str(xml_path))
            entries = parser.parse_all()
            
            if not entries:
                logger.error("❌ 未解析到任何数据")
                return False
            
            # 2. 加载到数据库
            success = self.load_sdn_entries(entries)
            
            if success:
                logger.info(f"✅ 成功加载 {len(entries)} 条记录")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ 从XML加载失败: {e}")
            return False
    
    def get_statistics(self) -> dict:
        """
        获取数据统计信息
        
        Returns:
            统计信息字典
        """
        try:
            stats = {}
            
            with db_manager.get_duckdb_connection() as conn:
                # SDN条目总数
                result = conn.execute("SELECT COUNT(*) FROM ofac_sdn_entries").fetchone()
                stats['total_entries'] = result[0] if result else 0
                
                # 按类型统计
                result = conn.execute("""
                    SELECT sdn_type, COUNT(*) as count 
                    FROM ofac_sdn_entries 
                    GROUP BY sdn_type
                    ORDER BY count DESC
                """).fetchall()
                stats['by_type'] = {row[0]: row[1] for row in result}
                
                # 别名数量
                result = conn.execute("SELECT COUNT(*) FROM ofac_sdn_aliases").fetchone()
                stats['total_aliases'] = result[0] if result else 0
                
                # 地址数量
                result = conn.execute("SELECT COUNT(*) FROM ofac_sdn_addresses").fetchone()
                stats['total_addresses'] = result[0] if result else 0
                
                # 证件数量
                result = conn.execute("SELECT COUNT(*) FROM ofac_sdn_ids").fetchone()
                stats['total_ids'] = result[0] if result else 0
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ 获取统计信息失败: {e}")
            return {}


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/ofac_loader.log", rotation="10 MB")
    
    loader = OFACDataLoader()
    
    # 从XML文件加载
    xml_path = Path("data/ofac/sdn_enhanced_20251015_120000/sdn_enhanced.xml")
    
    if xml_path.exists():
        success = loader.load_from_xml(xml_path)
        
        if success:
            # 显示统计信息
            stats = loader.get_statistics()
            print(f"\n数据加载统计:")
            print(f"  SDN条目总数: {stats.get('total_entries', 0)}")
            print(f"  别名总数: {stats.get('total_aliases', 0)}")
            print(f"  地址总数: {stats.get('total_addresses', 0)}")
            print(f"  证件总数: {stats.get('total_ids', 0)}")
            
            if 'by_type' in stats:
                print(f"\n  按类型分布:")
                for sdn_type, count in stats['by_type'].items():
                    print(f"    {sdn_type}: {count}")
    else:
        print(f"❌ XML文件不存在: {xml_path}")

