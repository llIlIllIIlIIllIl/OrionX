"""
Redis缓存模块
Redis Caching Module
"""

import json
import pickle
from typing import Any, Optional, Union, Dict, List
from datetime import datetime, timedelta
from loguru import logger
import redis
from redis.exceptions import RedisError

from backend.core.config import settings


class CacheService:
    """缓存服务"""
    
    def __init__(self):
        """初始化缓存服务"""
        self.redis_client = None
        self.enabled = False
        self._connect()
    
    def _connect(self):
        """连接Redis"""
        try:
            if hasattr(settings, 'redis_url') and settings.redis_url:
                self.redis_client = redis.from_url(settings.redis_url)
                # 测试连接
                self.redis_client.ping()
                self.enabled = True
                logger.info("Redis缓存连接成功")
            else:
                logger.warning("Redis配置未找到，缓存功能已禁用")
                self.enabled = False
        except Exception as e:
            logger.error(f"Redis连接失败: {e}")
            self.enabled = False
    
    def _serialize(self, value: Any) -> bytes:
        """序列化值"""
        try:
            if isinstance(value, (str, int, float, bool)):
                return json.dumps(value).encode('utf-8')
            else:
                return pickle.dumps(value)
        except Exception as e:
            logger.error(f"序列化失败: {e}")
            return pickle.dumps(value)
    
    def _deserialize(self, value: bytes) -> Any:
        """反序列化值"""
        try:
            # 尝试JSON反序列化
            json_value = json.loads(value.decode('utf-8'))
            return json_value
        except:
            try:
                # 尝试pickle反序列化
                return pickle.loads(value)
            except Exception as e:
                logger.error(f"反序列化失败: {e}")
                return None
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if not self.enabled:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value is None:
                return None
            return self._deserialize(value)
        except RedisError as e:
            logger.error(f"获取缓存失败: {e}")
            return None
    
    def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None
    ) -> bool:
        """设置缓存值"""
        if not self.enabled:
            return False
        
        try:
            serialized_value = self._serialize(value)
            if expire:
                return self.redis_client.setex(key, expire, serialized_value)
            else:
                return self.redis_client.set(key, serialized_value)
        except RedisError as e:
            logger.error(f"设置缓存失败: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存"""
        if not self.enabled:
            return False
        
        try:
            return bool(self.redis_client.delete(key))
        except RedisError as e:
            logger.error(f"删除缓存失败: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if not self.enabled:
            return False
        
        try:
            return bool(self.redis_client.exists(key))
        except RedisError as e:
            logger.error(f"检查缓存存在性失败: {e}")
            return False
    
    def expire(self, key: str, seconds: int) -> bool:
        """设置过期时间"""
        if not self.enabled:
            return False
        
        try:
            return bool(self.redis_client.expire(key, seconds))
        except RedisError as e:
            logger.error(f"设置过期时间失败: {e}")
            return False
    
    def ttl(self, key: str) -> int:
        """获取剩余过期时间"""
        if not self.enabled:
            return -1
        
        try:
            return self.redis_client.ttl(key)
        except RedisError as e:
            logger.error(f"获取TTL失败: {e}")
            return -1
    
    def clear_pattern(self, pattern: str) -> int:
        """清除匹配模式的键"""
        if not self.enabled:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except RedisError as e:
            logger.error(f"清除缓存模式失败: {e}")
            return 0
    
    def get_or_set(
        self,
        key: str,
        func,
        expire: Optional[int] = None,
        *args,
        **kwargs
    ) -> Any:
        """获取缓存或设置缓存"""
        # 尝试获取缓存
        cached_value = self.get(key)
        if cached_value is not None:
            return cached_value
        
        # 缓存未命中，执行函数
        try:
            value = func(*args, **kwargs)
            if value is not None:
                self.set(key, value, expire)
            return value
        except Exception as e:
            logger.error(f"执行缓存函数失败: {e}")
            raise
    
    def cache_screening_result(
        self,
        customer_name: str,
        screening_result: Dict[str, Any],
        expire: int = 3600
    ) -> bool:
        """缓存筛查结果"""
        key = f"screening:{hash(customer_name)}"
        return self.set(key, screening_result, expire)
    
    def get_screening_result(self, customer_name: str) -> Optional[Dict[str, Any]]:
        """获取筛查结果缓存"""
        key = f"screening:{hash(customer_name)}"
        return self.get(key)
    
    def cache_ofac_data(
        self,
        data_type: str,
        data: List[Dict[str, Any]],
        expire: int = 86400
    ) -> bool:
        """缓存OFAC数据"""
        key = f"ofac:{data_type}"
        return self.set(key, data, expire)
    
    def get_ofac_data(self, data_type: str) -> Optional[List[Dict[str, Any]]]:
        """获取OFAC数据缓存"""
        key = f"ofac:{data_type}"
        return self.get(key)
    
    def cache_user_session(
        self,
        user_id: str,
        session_data: Dict[str, Any],
        expire: int = 1800
    ) -> bool:
        """缓存用户会话"""
        key = f"session:{user_id}"
        return self.set(key, session_data, expire)
    
    def get_user_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        """获取用户会话缓存"""
        key = f"session:{user_id}"
        return self.get(key)
    
    def invalidate_user_session(self, user_id: str) -> bool:
        """失效用户会话"""
        key = f"session:{user_id}"
        return self.delete(key)
    
    def cache_performance_metrics(
        self,
        metrics: Dict[str, Any],
        expire: int = 300
    ) -> bool:
        """缓存性能指标"""
        key = f"metrics:{datetime.now().strftime('%Y%m%d%H%M')}"
        return self.set(key, metrics, expire)
    
    def get_performance_metrics(self, timestamp: str) -> Optional[Dict[str, Any]]:
        """获取性能指标缓存"""
        key = f"metrics:{timestamp}"
        return self.get(key)
    
    def cache_batch_screening(
        self,
        batch_id: str,
        batch_data: Dict[str, Any],
        expire: int = 3600
    ) -> bool:
        """缓存批量筛查结果"""
        key = f"batch:{batch_id}"
        return self.set(key, batch_data, expire)
    
    def get_batch_screening(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """获取批量筛查缓存"""
        key = f"batch:{batch_id}"
        return self.get(key)
    
    def invalidate_batch_screening(self, batch_id: str) -> bool:
        """失效批量筛查缓存"""
        key = f"batch:{batch_id}"
        return self.delete(key)
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        if not self.enabled:
            return {
                "enabled": False,
                "message": "Redis缓存未启用"
            }
        
        try:
            info = self.redis_client.info()
            return {
                "enabled": True,
                "connected_clients": info.get("connected_clients", 0),
                "used_memory": info.get("used_memory", 0),
                "used_memory_human": info.get("used_memory_human", "0B"),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "hit_rate": self._calculate_hit_rate(info),
                "total_keys": self.redis_client.dbsize()
            }
        except RedisError as e:
            logger.error(f"获取缓存统计失败: {e}")
            return {
                "enabled": True,
                "error": str(e)
            }
    
    def _calculate_hit_rate(self, info: Dict[str, Any]) -> float:
        """计算缓存命中率"""
        hits = info.get("keyspace_hits", 0)
        misses = info.get("keyspace_misses", 0)
        total = hits + misses
        return (hits / total * 100) if total > 0 else 0.0
    
    def clear_all(self) -> bool:
        """清空所有缓存"""
        if not self.enabled:
            return False
        
        try:
            self.redis_client.flushdb()
            logger.info("缓存已清空")
            return True
        except RedisError as e:
            logger.error(f"清空缓存失败: {e}")
            return False


# 全局缓存服务实例
cache_service = CacheService()
