"""
PostgreSQL 数据库初始化脚本
Database Initialization Script
"""

import sys
from pathlib import Path
from loguru import logger
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.core.config import get_value


def create_database_if_not_exists():
    """创建数据库（如果不存在）"""
    
    db_config = {
        'host': get_value('database.postgresql.host', 'localhost'),
        'port': get_value('database.postgresql.port', 5432),
        'user': get_value('database.postgresql.user', 'postgres'),
        'password': get_value('database.postgresql.password', ''),
    }
    
    database_name = get_value('database.postgresql.database', 'orionx')
    
    try:
        # 连接到 postgres 默认数据库
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        cur = conn.cursor()
        
        # 检查数据库是否存在
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database_name,))
        exists = cur.fetchone()
        
        if not exists:
            cur.execute(f'CREATE DATABASE {database_name}')
            logger.info(f"✅ 数据库 '{database_name}' 创建成功")
        else:
            logger.info(f"ℹ️  数据库 '{database_name}' 已存在")
        
        cur.close()
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 创建数据库失败: {e}")
        return False


def init_schema():
    """初始化数据库架构"""
    
    db_config = {
        'host': get_value('database.postgresql.host', 'localhost'),
        'port': get_value('database.postgresql.port', 5432),
        'database': get_value('database.postgresql.database', 'orionx'),
        'user': get_value('database.postgresql.user', 'postgres'),
        'password': get_value('database.postgresql.password', ''),
    }
    
    try:
        conn = psycopg2.connect(**db_config)
        cur = conn.cursor()
        
        # 读取 schema.sql 文件
        schema_file = Path(__file__).parent / 'schema.sql'
        
        if not schema_file.exists():
            logger.error(f"❌ Schema文件不存在: {schema_file}")
            return False
        
        with open(schema_file, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # 执行 schema
        cur.execute(schema_sql)
        conn.commit()
        
        logger.info("✅ 数据库架构初始化成功")
        
        # 验证表是否创建成功
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name
        """)
        
        tables = cur.fetchall()
        logger.info(f"已创建表数量: {len(tables)}")
        logger.info("表列表:")
        for table in tables:
            logger.info(f"  - {table[0]}")
        
        cur.close()
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 初始化数据库架构失败: {e}")
        return False


def verify_database():
    """验证数据库连接和表结构"""
    
    from backend.database.connection import db_manager
    
    try:
        # 健康检查
        if not db_manager.health_check():
            logger.error("❌ 数据库健康检查失败")
            return False
        
        logger.info("✅ 数据库连接正常")
        
        # 查询统计信息
        with db_manager.get_cursor() as cur:
            # 查询总表数
            cur.execute("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            table_count = cur.fetchone()['count']
            
            # 查询索引数
            cur.execute("""
                SELECT COUNT(*) 
                FROM pg_indexes 
                WHERE schemaname = 'public'
            """)
            index_count = cur.fetchone()['count']
            
            # 查询视图数
            cur.execute("""
                SELECT COUNT(*) 
                FROM information_schema.views 
                WHERE table_schema = 'public'
            """)
            view_count = cur.fetchone()['count']
            
            logger.info(f"数据库统计信息:")
            logger.info(f"  - 表数量: {table_count}")
            logger.info(f"  - 索引数量: {index_count}")
            logger.info(f"  - 视图数量: {view_count}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据库验证失败: {e}")
        return False


def main():
    """主函数"""
    logger.info("=" * 80)
    logger.info("OrionX PostgreSQL 数据库初始化")
    logger.info("=" * 80)
    
    # 步骤 1: 创建数据库
    logger.info("\n步骤 1: 创建数据库...")
    if not create_database_if_not_exists():
        logger.error("数据库创建失败，终止初始化")
        return False
    
    # 步骤 2: 初始化架构
    logger.info("\n步骤 2: 初始化数据库架构...")
    if not init_schema():
        logger.error("数据库架构初始化失败，终止初始化")
        return False
    
    # 步骤 3: 验证数据库
    logger.info("\n步骤 3: 验证数据库...")
    if not verify_database():
        logger.error("数据库验证失败")
        return False
    
    logger.info("\n" + "=" * 80)
    logger.info("✅ 数据库初始化完成！")
    logger.info("=" * 80)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

