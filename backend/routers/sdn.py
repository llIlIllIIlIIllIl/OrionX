"""
SDN 数据查询 API 路由
SDN Data Query API Routes
"""

from fastapi import APIRouter, Query, HTTPException, Path
from loguru import logger
from typing import Optional

from backend.models.schemas import (
    SdnEntriesResponse,
    SdnDetailResponse
)
from backend.services.sdn_service import SdnService

router = APIRouter(prefix="/sdn", tags=["SDN"])
sdn_service = SdnService()


@router.get(
    "/entries",
    response_model=SdnEntriesResponse,
    summary="查询 SDN 条目列表",
    description="分页查询 SDN 条目，支持关键词搜索和类型过滤"
)
async def get_sdn_entries(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词（姓名）"),
    type: Optional[str] = Query(None, description="类型过滤（individual, entity, vessel）")
):
    """
    查询 SDN 条目列表
    
    - **page**: 页码（从1开始）
    - **limit**: 每页数量（1-100）
    - **search**: 搜索关键词（可选）
    - **type**: 类型过滤（可选）
    """
    try:
        data = await sdn_service.get_sdn_entries(
            page=page,
            limit=limit,
            search=search,
            sdn_type=type
        )
        
        return SdnEntriesResponse(
            status="success",
            data=data
        )
    except Exception as e:
        logger.error(f"查询 SDN 条目失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/entries/{uid}",
    response_model=SdnDetailResponse,
    summary="获取 SDN 详情",
    description="获取指定 SDN 条目的完整详细信息，包括别名、地址、证件等"
)
async def get_sdn_detail(
    uid: int = Path(..., description="SDN UID")
):
    """
    获取 SDN 详情
    
    - **uid**: SDN 唯一标识符
    """
    try:
        data = await sdn_service.get_sdn_detail(uid)
        
        if not data:
            raise HTTPException(status_code=404, detail=f"未找到 UID 为 {uid} 的 SDN 条目")
        
        return SdnDetailResponse(
            status="success",
            data=data
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取 SDN 详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

