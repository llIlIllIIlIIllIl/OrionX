"""
OFAC数据入库模块 (PostgreSQL版本)
OFAC Data Loader Module for PostgreSQL
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
from loguru import logger
from tqdm import tqdm

from backend.database.connection import db_manager
from src.modules.ofac_parser import SDNEntry, OFACXMLParser


class OFACDataLoaderPG:
    """OFAC数据加载器 - 将解析数据存入PostgreSQL"""
    
    def __init__(self):
        """初始化加载器"""
        self.batch_size = 1000  # 批量插入大小
    
    def load_all_sdn_data(self, entries: List[SDNEntry]) -> int:
        """
        加载所有SDN数据(主表+关联表)
        
        Args:
            entries: SDN条目列表
        
        Returns:
            成功加载的记录数
        """
        logger.info(f"开始加载 {len(entries)} 条SDN记录到PostgreSQL...")
        
        try:
            # 1. 加载主表
            count1 = self.load_sdn_entries(entries)
            
            # 1.1 同步到抽象实体表（ofac_parties）
            self.sync_parties_from_sdn(entries)
            
            # 2. 加载制裁项目
            count2 = self.load_programs(entries)
            
            # 3. 加载别名
            count3 = self.load_aliases(entries)
            
            # 4. 加载地址
            count4 = self.load_addresses(entries)
            
            # 5. 加载国籍
            count5 = self.load_nationalities(entries)
            
            # 6. 加载公民身份
            count6 = self.load_citizenships(entries)
            
            # 7. 加载出生日期
            count7 = self.load_dates_of_birth(entries)
            
            # 8. 加载出生地点
            count8 = self.load_places_of_birth(entries)
            
            # 9. 加载证件信息
            count9 = self.load_ids(entries)
            
            # 10. 加载船舶信息
            count10 = self.load_vessel_info(entries)
            
            # 11. 构建地点映射到 ofac_party_locations（基于已有地址与 ofac_parties 映射）
            self.load_party_locations_from_addresses(entries)
            
            logger.info(f"✅ 所有数据加载完成!")
            logger.info(f"   主表: {count1}")
            logger.info(f"   制裁项目: {count2}")
            logger.info(f"   别名: {count3}")
            logger.info(f"   地址: {count4}")
            logger.info(f"   国籍: {count5}")
            logger.info(f"   公民身份: {count6}")
            logger.info(f"   出生日期: {count7}")
            logger.info(f"   出生地点: {count8}")
            logger.info(f"   证件信息: {count9}")
            logger.info(f"   船舶信息: {count10}")
            
            return count1
            
        except Exception as e:
            logger.error(f"❌ 数据加载失败: {e}")
            raise
    
    def load_sdn_entries(self, entries: List[SDNEntry]) -> int:
        """加载SDN主表"""
        logger.info("加载SDN主表...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            for i in tqdm(range(0, len(entries), self.batch_size), desc="SDN主表"):
                batch = entries[i:i + self.batch_size]
                
                for entry in batch:
                    name_vector = f"{entry.first_name or ''} {entry.last_name}".strip().upper()
                    
                    cur.execute("""
                        INSERT INTO ofac_sdn_entries (
                            uid, first_name, last_name, title, sdn_type,
                            remarks, data_source, list_type, publication_date
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (uid) DO UPDATE SET
                            first_name = EXCLUDED.first_name,
                            last_name = EXCLUDED.last_name,
                            title = EXCLUDED.title,
                            sdn_type = EXCLUDED.sdn_type,
                            remarks = EXCLUDED.remarks,
                            data_source = EXCLUDED.data_source,
                            list_type = EXCLUDED.list_type,
                            publication_date = EXCLUDED.publication_date,
                            updated_at = CURRENT_TIMESTAMP
                    """, (
                        entry.uid,
                        entry.first_name,
                        entry.last_name,
                        entry.title,
                        entry.sdn_type,
                        entry.remarks,
                        'SDN_ENHANCED',
                        'SDN',
                        None
                    ))
                    count += 1
        
        return count
    
    def load_programs(self, entries: List[SDNEntry]) -> int:
        """加载制裁项目"""
        logger.info("加载制裁项目...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            # 先删除旧数据
            cur.execute("DELETE FROM ofac_sdn_programs")
            
            for entry in tqdm(entries, desc="制裁项目"):
                for program in entry.programs:
                    cur.execute("""
                        INSERT INTO ofac_sdn_programs (sdn_uid, program_code)
                        VALUES (%s, %s)
                    """, (entry.uid, program))
                    count += 1
        
        return count
    
    def load_aliases(self, entries: List[SDNEntry]) -> int:
        """加载别名"""
        logger.info("加载别名...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            # 先删除旧数据
            cur.execute("DELETE FROM ofac_sdn_aliases")
            
            for entry in tqdm(entries, desc="别名"):
                for alias in entry.aliases:
                    full_name = f"{alias.get('first_name', '')} {alias.get('last_name', '')}".strip()
                    
                    cur.execute("""
                        INSERT INTO ofac_sdn_aliases (
                            sdn_uid, alias_type, category, 
                            first_name, last_name, full_name
                        ) VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        entry.uid,
                        alias.get('type'),
                        alias.get('category'),
                        alias.get('first_name'),
                        alias.get('last_name'),
                        full_name
                    ))
                    count += 1
        
        return count
    
    def load_addresses(self, entries: List[SDNEntry]) -> int:
        """加载地址"""
        logger.info("加载地址...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            # 先删除旧数据
            cur.execute("DELETE FROM ofac_sdn_addresses")
            
            for entry in tqdm(entries, desc="地址"):
                for addr in entry.addresses:
                    full_addr = ' '.join(filter(None, [
                        addr.get('address1'),
                        addr.get('address2'),
                        addr.get('address3'),
                        addr.get('city'),
                        addr.get('state_province'),
                        addr.get('postal_code'),
                        addr.get('country')
                    ]))
                    
                    cur.execute("""
                        INSERT INTO ofac_sdn_addresses (
                            sdn_uid, address_uid, address1, address2, address3,
                            city, state_province, postal_code, country, full_address
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        entry.uid,
                        addr.get('uid'),
                        addr.get('address1'),
                        addr.get('address2'),
                        addr.get('address3'),
                        addr.get('city'),
                        addr.get('state_province'),
                        addr.get('postal_code'),
                        addr.get('country'),
                        full_addr
                    ))
                    count += 1
        
        return count
    
    def load_nationalities(self, entries: List[SDNEntry]) -> int:
        """加载国籍"""
        logger.info("加载国籍...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_nationalities")
            
            for entry in tqdm(entries, desc="国籍"):
                for nat in entry.nationalities:
                    cur.execute("""
                        INSERT INTO ofac_sdn_nationalities (
                            sdn_uid, nationality_uid, country, main_entry
                        ) VALUES (%s, %s, %s, %s)
                    """, (
                        entry.uid,
                        nat.get('uid'),
                        nat.get('country'),
                        nat.get('main_entry', False)
                    ))
                    count += 1
        
        return count
    
    def load_citizenships(self, entries: List[SDNEntry]) -> int:
        """加载公民身份"""
        logger.info("加载公民身份...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_citizenships")
            
            for entry in tqdm(entries, desc="公民身份"):
                for cit in entry.citizenships:
                    cur.execute("""
                        INSERT INTO ofac_sdn_citizenships (
                            sdn_uid, citizenship_uid, country, main_entry
                        ) VALUES (%s, %s, %s, %s)
                    """, (
                        entry.uid,
                        cit.get('uid'),
                        cit.get('country'),
                        cit.get('main_entry', False)
                    ))
                    count += 1
        
        return count
    
    def load_dates_of_birth(self, entries: List[SDNEntry]) -> int:
        """加载出生日期"""
        logger.info("加载出生日期...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_dates_of_birth")
            
            for entry in tqdm(entries, desc="出生日期"):
                for dob in entry.dates_of_birth:
                    cur.execute("""
                        INSERT INTO ofac_sdn_dates_of_birth (
                            sdn_uid, dob_uid, date_of_birth, main_entry
                        ) VALUES (%s, %s, %s, %s)
                    """, (
                        entry.uid,
                        dob.get('uid'),
                        dob.get('date'),
                        dob.get('main_entry', False)
                    ))
                    count += 1
        
        return count
    
    def load_places_of_birth(self, entries: List[SDNEntry]) -> int:
        """加载出生地点"""
        logger.info("加载出生地点...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_places_of_birth")
            
            for entry in tqdm(entries, desc="出生地点"):
                for pob in entry.places_of_birth:
                    cur.execute("""
                        INSERT INTO ofac_sdn_places_of_birth (
                            sdn_uid, pob_uid, place_of_birth, main_entry
                        ) VALUES (%s, %s, %s, %s)
                    """, (
                        entry.uid,
                        pob.get('uid'),
                        pob.get('place'),
                        pob.get('main_entry', False)
                    ))
                    count += 1
        
        return count
    
    def load_ids(self, entries: List[SDNEntry]) -> int:
        """加载证件信息"""
        logger.info("加载证件信息...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_ids")
            
            for entry in tqdm(entries, desc="证件信息"):
                for id_info in entry.id_list:
                    cur.execute("""
                        INSERT INTO ofac_sdn_ids (
                            sdn_uid, id_uid, id_type, id_number, 
                            id_country, issue_date, expiration_date
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        entry.uid,
                        id_info.get('uid'),
                        id_info.get('type'),
                        id_info.get('number'),
                        id_info.get('country'),
                        id_info.get('issue_date'),
                        id_info.get('expiration_date')
                    ))
                    count += 1
        
        return count
    
    def load_vessel_info(self, entries: List[SDNEntry]) -> int:
        """加载船舶信息"""
        logger.info("加载船舶信息...")
        count = 0
        
        with db_manager.get_cursor() as cur:
            cur.execute("DELETE FROM ofac_sdn_vessel_info")
            
            for entry in tqdm(entries, desc="船舶信息"):
                if entry.vessel_info:
                    vessel = entry.vessel_info
                    cur.execute("""
                        INSERT INTO ofac_sdn_vessel_info (
                            sdn_uid, vessel_uid, vessel_type, vessel_flag,
                            vessel_owner, tonnage, gross_registered_tonnage, call_sign
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        entry.uid,
                        vessel.get('uid'),
                        vessel.get('type'),
                        vessel.get('flag'),
                        vessel.get('owner'),
                        vessel.get('tonnage'),
                        vessel.get('gross_registered_tonnage'),
                        vessel.get('call_sign')
                    ))
                    count += 1
        
        return count

    def sync_parties_from_sdn(self, entries: List[SDNEntry]) -> int:
        """将 SDN 主表映射同步到 ofac_parties（Advanced/Consolidated 抽象层）"""
        logger.info("同步抽象实体表 ofac_parties（来自SDN主表）...")
        inserted = 0
        # 采用短连接上下文，执行完成即释放连接
        with db_manager.get_cursor() as cur:
            for i in tqdm(range(0, len(entries), self.batch_size), desc="抽象实体"):
                batch = entries[i:i + self.batch_size]
                for entry in batch:
                    primary_name = (f"{(entry.first_name or '').strip()} {(entry.last_name or '').strip()}").strip() or (entry.last_name or '')
                    party_type = (entry.sdn_type or 'unknown').lower()
                    data_source = 'SDN_ENHANCED'  # 默认来源；由上游解析器/工作流按实际数据源覆盖更佳
                    list_type = 'SDN'
                    external_ref = str(entry.uid)
                    cur.execute(
                        """
                        INSERT INTO ofac_parties (
                            party_type, primary_name, data_source, external_ref, list_type, publication_date
                        ) VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (data_source, external_ref) DO UPDATE SET
                            party_type = EXCLUDED.party_type,
                            primary_name = EXCLUDED.primary_name,
                            list_type = EXCLUDED.list_type,
                            publication_date = EXCLUDED.publication_date,
                            updated_at = CURRENT_TIMESTAMP
                        """,
                        (
                            party_type,
                            primary_name[:500],
                            data_source,
                            external_ref,
                            list_type,
                            None
                        )
                    )
                    inserted += 1
        logger.info(f"✅ 抽象实体同步完成: {inserted}")
        return inserted

    def _get_party_id_by_sdn_uid(self, cur, sdn_uid: int) -> Optional[int]:
        cur.execute("SELECT id FROM ofac_parties WHERE data_source=%s AND external_ref=%s", ("SDN_ENHANCED", str(sdn_uid)))
        row = cur.fetchone()
        return row["id"] if row else None

    def _get_or_create_location(self, cur, name: Optional[str], country_code: Optional[str], country_name: Optional[str]) -> Optional[int]:
        key_name = (name or country_name or "").strip()
        if not key_name and not country_code:
            return None
        # 尝试查找相同名称/国家
        cur.execute(
            "SELECT id FROM ofac_locations WHERE (location_name = %s OR (location_name IS NULL AND %s IS NULL)) AND (country_code = %s OR (country_code IS NULL AND %s IS NULL)) AND (country_name = %s OR (country_name IS NULL AND %s IS NULL)) LIMIT 1",
            (key_name if key_name else None, key_name if key_name else None, country_code, country_code, country_name, country_name)
        )
        row = cur.fetchone()
        if row:
            return row["id"]
        # 插入（使用现有列，id 自增）
        cur.execute(
            """
            INSERT INTO ofac_locations (location_name, country_code, country_name, region, coordinates, data_source)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (key_name if key_name else None, country_code, country_name, None, None, "SDN_ENHANCED")
        )
        new_id = cur.fetchone()["id"]
        return new_id

    def load_party_locations_from_addresses(self, entries: List[SDNEntry]) -> int:
        """基于已加载的地址，为每个 SDN 映射 ofac_party_locations（role=address）"""
        logger.info("构建 ofac_party_locations 映射（来源：地址）...")
        inserted = 0
        with db_manager.get_cursor() as cur:
            for entry in tqdm(entries, desc="地点映射"):
                party_id = self._get_party_id_by_sdn_uid(cur, entry.uid)
                if not party_id:
                    continue
                for addr in entry.addresses:
                    loc_name = " ".join(filter(None, [addr.get('city'), addr.get('state_province'), addr.get('country')])).strip() or addr.get('country')
                    country_code = None  # SDN地址无标准两位码，此处留空
                    country_name = addr.get('country')
                    location_id = self._get_or_create_location(cur, loc_name, country_code, country_name)
                    if not location_id:
                        continue
                    # 先查重，再插入，避免依赖表达式唯一约束名
                    cur.execute(
                        "SELECT 1 FROM ofac_party_locations WHERE party_id=%s AND location_id=%s AND COALESCE(role,'')=%s LIMIT 1",
                        (party_id, location_id, 'address')
                    )
                    exists = cur.fetchone() is not None
                    if not exists:
                        cur.execute(
                            """
                            INSERT INTO ofac_party_locations (party_id, location_id, role)
                            VALUES (%s, %s, %s)
                            """,
                            (party_id, location_id, 'address')
                        )
                        inserted += 1
        logger.info(f"✅ 地点映射完成: {inserted}")
        return inserted

    def load_party_relationships(self, relationships: List[dict]) -> int:
        """
        导入 Advanced 关系列表到 ofac_party_relationships。
        期望关系项结构示例：
        {
            "from_external_ref": "<sdn_uid_or_distinct_party_id>",
            "to_external_ref": "<sdn_uid_or_distinct_party_id>",
            "from_source": "SDN_ENHANCED" | "SDN_ADVANCED" | "CONSOLIDATED",
            "to_source": "SDN_ENHANCED" | "SDN_ADVANCED" | "CONSOLIDATED",
            "relationship_type": "ownership",
            "details": {"share": 75}
        }
        """
        if not relationships:
            logger.info("无可导入的 Advanced 关系数据")
            return 0
        logger.info(f"导入 Advanced 关系：{len(relationships)} 条")
        inserted = 0
        with db_manager.get_cursor() as cur:
            for rel in tqdm(relationships, desc="关系导入"):
                from_source = rel.get("from_source") or "SDN_ADVANCED"
                to_source = rel.get("to_source") or "SDN_ADVANCED"
                from_ext = rel.get("from_external_ref")
                to_ext = rel.get("to_external_ref")
                if not from_ext or not to_ext:
                    continue
                # 解析来源并定位 party_id（兼容 SDN_ENHANCED 使用 uid 作为 external_ref）
                cur.execute("SELECT id FROM ofac_parties WHERE data_source=%s AND external_ref=%s", (from_source, str(from_ext)))
                row_from = cur.fetchone()
                cur.execute("SELECT id FROM ofac_parties WHERE data_source=%s AND external_ref=%s", (to_source, str(to_ext)))
                row_to = cur.fetchone()
                if not row_from or not row_to:
                    continue
                from_pid = row_from["id"]
                to_pid = row_to["id"]
                cur.execute(
                    """
                    INSERT INTO ofac_party_relationships (from_party_id, to_party_id, relationship_type, relationship_details)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (from_pid, to_pid, rel.get("relationship_type"), rel.get("details"))
                )
                inserted += 1
        logger.info(f"✅ Advanced 关系导入完成: {inserted}")
        return inserted

