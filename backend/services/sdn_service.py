"""
SDN 数据查询服务
SDN Data Query Service
"""

from typing import Dict, List, Optional
from loguru import logger

from backend.database.connection import db_manager
from backend.models.schemas import (
    SdnEntry,
    SdnEntriesData
)


class SdnService:
    """SDN 数据服务"""
    
    def __init__(self):
        """初始化 SDN 服务"""
        self.db = db_manager
    
    async def get_sdn_entries(
        self,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
        sdn_type: Optional[str] = None
    ) -> SdnEntriesData:
        """
        获取 SDN 条目列表
        
        Args:
            page: 页码
            limit: 每页数量
            search: 搜索关键词
            sdn_type: SDN类型过滤
        
        Returns:
            SDN 条目数据
        """
        offset = (page - 1) * limit
        
        with self.db.get_cursor() as cur:
            # 构建查询条件
            where_clauses = []
            params = []
            
            if search:
                where_clauses.append("""
                    (UPPER(e.name_search_vector) LIKE %s 
                     OR UPPER(e.first_name) LIKE %s 
                     OR UPPER(e.last_name) LIKE %s)
                """)
                search_pattern = f"%{search.upper()}%"
                params.extend([search_pattern, search_pattern, search_pattern])
            
            if sdn_type:
                where_clauses.append("e.sdn_type = %s")
                params.append(sdn_type)
            
            where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            # 获取总数
            cur.execute(f"""
                SELECT COUNT(*) as count 
                FROM ofac_sdn_entries e
                WHERE {where_clause}
            """, params)
            total = cur.fetchone()['count']
            
            # 获取分页数据
            params.extend([limit, offset])
            cur.execute(f"""
                SELECT 
                    e.uid,
                    e.first_name,
                    e.last_name,
                    e.title,
                    e.sdn_type,
                    e.remarks,
                    ARRAY_AGG(DISTINCT p.program_code) FILTER (WHERE p.program_code IS NOT NULL) as programs
                FROM ofac_sdn_entries e
                LEFT JOIN ofac_sdn_programs p ON e.uid = p.sdn_uid
                WHERE {where_clause}
                GROUP BY e.uid, e.first_name, e.last_name, e.title, e.sdn_type, e.remarks
                ORDER BY e.uid
                LIMIT %s OFFSET %s
            """, params)
            
            entries = []
            for row in cur.fetchall():
                entries.append(SdnEntry(
                    uid=row['uid'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    title=row['title'],
                    sdn_type=row['sdn_type'],
                    programs=row['programs'] or [],
                    remarks=row['remarks']
                ))
        
        return SdnEntriesData(
            total=total,
            page=page,
            limit=limit,
            entries=entries
        )
    
    async def get_sdn_detail(self, uid: int) -> Dict:
        """
        获取 SDN 详细信息
        
        Args:
            uid: SDN UID
        
        Returns:
            SDN 详细信息
        """
        with self.db.get_cursor() as cur:
            # 获取主信息
            cur.execute("""
                SELECT 
                    e.uid,
                    e.first_name,
                    e.last_name,
                    e.title,
                    e.sdn_type,
                    e.remarks,
                    ARRAY_AGG(DISTINCT p.program_code) FILTER (WHERE p.program_code IS NOT NULL) as programs
                FROM ofac_sdn_entries e
                LEFT JOIN ofac_sdn_programs p ON e.uid = p.sdn_uid
                WHERE e.uid = %s
                GROUP BY e.uid, e.first_name, e.last_name, e.title, e.sdn_type, e.remarks
            """, (uid,))
            
            entry = cur.fetchone()
            
            if not entry:
                return None
            
            # 获取别名
            cur.execute("""
                SELECT alias_type, category, first_name, last_name, full_name
                FROM ofac_sdn_aliases_strong
                WHERE sdn_uid = %s
            """, (uid,))
            aliases = cur.fetchall()
            
            # 获取地址
            cur.execute("""
                SELECT address1, address2, city, state_province, postal_code, country, full_address
                FROM ofac_sdn_addresses
                WHERE sdn_uid = %s
            """, (uid,))
            addresses = cur.fetchall()
            
            # 获取证件信息
            cur.execute("""
                SELECT id_type, id_number, id_country, issue_date, expiration_date
                FROM ofac_sdn_ids
                WHERE sdn_uid = %s
            """, (uid,))
            ids = cur.fetchall()
            
            # 获取国籍
            cur.execute("""
                SELECT country, main_entry
                FROM ofac_sdn_nationalities
                WHERE sdn_uid = %s
            """, (uid,))
            nationalities = cur.fetchall()
            
            # 获取出生日期
            cur.execute("""
                SELECT date_of_birth, main_entry
                FROM ofac_sdn_dates_of_birth
                WHERE sdn_uid = %s
            """, (uid,))
            dates_of_birth = cur.fetchall()
        
        return {
            'uid': entry['uid'],
            'first_name': entry['first_name'],
            'last_name': entry['last_name'],
            'title': entry['title'],
            'sdn_type': entry['sdn_type'],
            'programs': entry['programs'] or [],
            'remarks': entry['remarks'],
            'aliases': aliases,
            'addresses': addresses,
            'ids': ids,
            'nationalities': nationalities,
            'dates_of_birth': dates_of_birth
        }

