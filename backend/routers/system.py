"""
系统管理 API 路由
System Management API Routes
"""

from fastapi import APIRouter, HTTPException
from loguru import logger

from backend.models.schemas import (
    DatabaseStatsResponse,
    HealthResponse
)
from backend.services.system_service import SystemService

router = APIRouter(tags=["System"])
system_service = SystemService()


@router.get(
    "/database/stats",
    response_model=DatabaseStatsResponse,
    summary="获取数据库统计信息",
    description="获取 OFAC 数据库的统计信息，包括条目数、类型分布等"
)
async def get_database_stats():
    """
    获取数据库统计信息
    
    返回:
    - 总 SDN 条目数
    - 最后更新时间
    - 按类型统计
    - 按制裁项目统计
    """
    try:
        data = await system_service.get_database_stats()
        
        return DatabaseStatsResponse(
            status="success",
            data=data
        )
    except Exception as e:
        logger.error(f"获取数据库统计失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="健康检查",
    description="检查系统健康状态，包括数据库连接、版本信息等"
)
async def health_check():
    """
    健康检查
    
    返回:
    - 系统状态
    - 数据库连接状态
    - API 版本
    - 运行时间（秒）
    """
    try:
        data = await system_service.health_check()
        return data
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

