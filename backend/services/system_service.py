"""
系统管理服务
System Management Service
"""

from typing import Dict
from datetime import datetime
from loguru import logger
import time

from backend.database.connection import db_manager
from backend.models.schemas import DatabaseStats, HealthData


class SystemService:
    """系统服务"""
    
    # 记录服务启动时间
    _start_time = time.time()
    
    def __init__(self):
        """初始化系统服务"""
        self.db = db_manager
    
    async def get_database_stats(self) -> DatabaseStats:
        """
        获取数据库统计信息
        
        Returns:
            数据库统计数据
        """
        with self.db.get_cursor() as cur:
            # 获取总 SDN 条目数
            cur.execute("SELECT COUNT(*) as count FROM ofac_sdn_entries")
            total_entries = cur.fetchone()['count']
            
            # 获取最后更新时间
            cur.execute("""
                SELECT MAX(download_time) as last_update 
                FROM ofac_download_log 
                WHERE status = 'success'
            """)
            last_update_row = cur.fetchone()
            last_update = last_update_row['last_update'] if last_update_row else None
            
            # 按类型统计
            cur.execute("""
                SELECT sdn_type, COUNT(*) as count
                FROM ofac_sdn_entries
                GROUP BY sdn_type
            """)
            entries_by_type = {row['sdn_type']: row['count'] for row in cur.fetchall()}
            
            # 按项目统计
            cur.execute("""
                SELECT p.program_code, COUNT(DISTINCT e.uid) as count
                FROM ofac_sdn_entries e
                JOIN ofac_sdn_programs p ON e.uid = p.sdn_uid
                GROUP BY p.program_code
                ORDER BY count DESC
                LIMIT 20
            """)
            entries_by_program = {row['program_code']: row['count'] for row in cur.fetchall()}
        
        return DatabaseStats(
            total_sdn_entries=total_entries,
            last_update=last_update,
            entries_by_type=entries_by_type,
            entries_by_program=entries_by_program
        )
    
    async def health_check(self) -> HealthData:
        """
        健康检查
        
        Returns:
            健康状态数据
        """
        # 检查数据库连接
        db_status = "connected" if self.db.health_check() else "disconnected"
        
        # 计算运行时间（秒）
        uptime = int(time.time() - self._start_time)
        
        # 系统状态
        status = "healthy" if db_status == "connected" else "unhealthy"
        
        return HealthData(
            status=status,
            database=db_status,
            version="1.0.0",
            uptime=uptime
        )

