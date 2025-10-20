"""
数据库连接基础测试
"""
from backend.database.connection import db_manager

def test_health_check():
    assert isinstance(db_manager.health_check(), bool)
