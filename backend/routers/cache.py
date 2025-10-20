"""
缓存管理API路由
Cache Management API Routes
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from backend.core.cache import cache_service


router = APIRouter(prefix="/cache", tags=["Cache"])


@router.get(
    "/stats",
    summary="缓存统计信息",
    description="获取Redis缓存统计信息"
)
async def get_cache_stats():
    """
    获取缓存统计信息
    
    Returns:
        dict: 缓存统计信息
    """
    try:
        stats = cache_service.get_cache_stats()
        
        return {
            "status": "success",
            "data": stats,
            "message": "缓存统计信息获取成功"
        }
    except Exception as e:
        logger.error(f"获取缓存统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/clear",
    summary="清空缓存",
    description="清空所有Redis缓存"
)
async def clear_cache():
    """
    清空所有缓存
    
    Returns:
        dict: 清空结果
    """
    try:
        success = cache_service.clear_all()
        
        if success:
            return {
                "status": "success",
                "message": "缓存清空成功"
            }
        else:
            raise HTTPException(status_code=500, detail="缓存清空失败")
            
    except Exception as e:
        logger.error(f"清空缓存失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/pattern/{pattern}",
    summary="按模式清除缓存",
    description="清除匹配指定模式的所有缓存键"
)
async def clear_cache_pattern(pattern: str):
    """
    按模式清除缓存
    
    - **pattern**: 缓存键模式（支持通配符）
    
    Returns:
        dict: 清除结果
    """
    try:
        deleted_count = cache_service.clear_pattern(pattern)
        
        return {
            "status": "success",
            "data": {
                "pattern": pattern,
                "deleted_count": deleted_count
            },
            "message": f"清除了{deleted_count}个匹配的缓存键"
        }
    except Exception as e:
        logger.error(f"按模式清除缓存失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/key/{key}",
    summary="获取缓存值",
    description="获取指定键的缓存值"
)
async def get_cache_value(key: str):
    """
    获取缓存值
    
    - **key**: 缓存键
    
    Returns:
        dict: 缓存值
    """
    try:
        value = cache_service.get(key)
        
        if value is None:
            raise HTTPException(status_code=404, detail="缓存键不存在")
        
        return {
            "status": "success",
            "data": {
                "key": key,
                "value": value,
                "exists": True
            },
            "message": "缓存值获取成功"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取缓存值失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/key/{key}",
    summary="删除缓存键",
    description="删除指定的缓存键"
)
async def delete_cache_key(key: str):
    """
    删除缓存键
    
    - **key**: 缓存键
    
    Returns:
        dict: 删除结果
    """
    try:
        success = cache_service.delete(key)
        
        if success:
            return {
                "status": "success",
                "message": f"缓存键 '{key}' 删除成功"
            }
        else:
            return {
                "status": "success",
                "message": f"缓存键 '{key}' 不存在或删除失败"
            }
    except Exception as e:
        logger.error(f"删除缓存键失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/key/{key}/exists",
    summary="检查缓存键是否存在",
    description="检查指定的缓存键是否存在"
)
async def check_cache_key_exists(key: str):
    """
    检查缓存键是否存在
    
    - **key**: 缓存键
    
    Returns:
        dict: 检查结果
    """
    try:
        exists = cache_service.exists(key)
        ttl = cache_service.ttl(key) if exists else -1
        
        return {
            "status": "success",
            "data": {
                "key": key,
                "exists": exists,
                "ttl": ttl
            },
            "message": f"缓存键 '{key}' {'存在' if exists else '不存在'}"
        }
    except Exception as e:
        logger.error(f"检查缓存键失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/keys",
    summary="获取缓存键列表",
    description="获取所有缓存键的列表"
)
async def get_cache_keys(
    pattern: str = Query("*", description="键模式"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量限制")
):
    """
    获取缓存键列表
    
    - **pattern**: 键模式（支持通配符）
    - **limit**: 返回数量限制
    
    Returns:
        dict: 缓存键列表
    """
    try:
        if not cache_service.enabled:
            raise HTTPException(status_code=503, detail="Redis缓存未启用")
        
        # 这里需要实现获取键列表的功能
        # 由于Redis的KEYS命令在生产环境中不推荐使用，
        # 这里只是示例实现
        keys = cache_service.redis_client.keys(pattern)[:limit]
        
        return {
            "status": "success",
            "data": {
                "keys": keys,
                "count": len(keys),
                "pattern": pattern
            },
            "message": f"找到{len(keys)}个匹配的缓存键"
        }
    except Exception as e:
        logger.error(f"获取缓存键列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
