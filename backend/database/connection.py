"""
PostgreSQL 数据库连接模块
Database Connection Module for PostgreSQL
"""

from contextlib import contextmanager
from typing import Generator, Optional
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from loguru import logger

from backend.core.config import get_value


class DatabaseManager:
    """PostgreSQL 数据库管理器"""
    
    _instance = None
    _connection_pool: Optional[pool.SimpleConnectionPool] = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化数据库管理器"""
        if not self._connection_pool:
            self._init_connection_pool()
    
    def _init_connection_pool(self):
        """初始化连接池"""
        try:
            db_config = {
                'host': get_value('database.postgresql.host', 'localhost'),
                'port': get_value('database.postgresql.port', 5432),
                'database': get_value('database.postgresql.database', 'orionx'),
                'user': get_value('database.postgresql.user', 'postgres'),
                'password': get_value('database.postgresql.password', ''),
            }
            
            min_conn = get_value('database.postgresql.pool_min', 2)
            max_conn = get_value('database.postgresql.pool_max', 10)
            
            self._connection_pool = pool.SimpleConnectionPool(
                min_conn,
                max_conn,
                **db_config
            )
            
            logger.info(f"✅ PostgreSQL连接池初始化成功: {db_config['host']}:{db_config['port']}/{db_config['database']}")
            
        except Exception as e:
            logger.error(f"❌ PostgreSQL连接池初始化失败: {e}")
            raise
    
    @contextmanager
    def get_connection(self, cursor_factory=RealDictCursor) -> Generator:
        """
        获取数据库连接（上下文管理器）
        
        Args:
            cursor_factory: 游标工厂，默认返回字典格式结果
        
        使用示例:
            with db_manager.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT * FROM table")
                    result = cur.fetchall()
        """
        conn = None
        try:
            conn = self._connection_pool.getconn()
            conn.cursor_factory = cursor_factory
            logger.debug("PostgreSQL连接已从连接池获取")
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            if conn:
                self._connection_pool.putconn(conn)
                logger.debug("PostgreSQL连接已归还连接池")
    
    @contextmanager
    def get_cursor(self, cursor_factory=RealDictCursor) -> Generator:
        """
        获取数据库游标（上下文管理器）
        
        更便捷的使用方式，自动管理连接和游标
        
        使用示例:
            with db_manager.get_cursor() as cur:
                cur.execute("SELECT * FROM table")
                result = cur.fetchall()
        """
        with self.get_connection(cursor_factory) as conn:
            with conn.cursor() as cur:
                yield cur
    
    def execute_query(self, query: str, params: tuple = None, fetch: str = 'all') -> list:
        """
        执行查询并返回结果
        
        Args:
            query: SQL查询语句
            params: 查询参数
            fetch: 'all', 'one', 'many', 'none'
        
        Returns:
            查询结果
        """
        with self.get_cursor() as cur:
            cur.execute(query, params)
            
            if fetch == 'all':
                return cur.fetchall()
            elif fetch == 'one':
                return cur.fetchone()
            elif fetch == 'many':
                return cur.fetchmany()
            else:
                return []
    
    def execute_many(self, query: str, data: list):
        """
        批量执行SQL语句
        
        Args:
            query: SQL语句
            data: 数据列表
        """
        with self.get_cursor() as cur:
            cur.executemany(query, data)
    
    def close_all_connections(self):
        """关闭所有连接"""
        if self._connection_pool:
            self._connection_pool.closeall()
            logger.info("所有PostgreSQL连接已关闭")
    
    def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            数据库是否可用
        """
        try:
            with self.get_cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()
                return result is not None
        except Exception as e:
            logger.error(f"数据库健康检查失败: {e}")
            return False


# 全局数据库管理器实例
db_manager = DatabaseManager()

