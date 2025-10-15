"""
制裁筛查 API 路由
Sanctions Screening API Routes
"""

from fastapi import APIRouter, Query, HTTPException
from loguru import logger
from typing import Optional

from backend.models.schemas import (
    ScreeningRequest,
    ScreeningResponse,
    BatchScreeningRequest,
    BatchScreeningResponse,
    ScreeningHistoryResponse,
    ScreeningConfig,
    RiskLevel
)
from backend.services.screening_service import ScreeningService

router = APIRouter(prefix="/screening", tags=["Screening"])
screening_service = ScreeningService()


@router.post(
    "/check",
    response_model=ScreeningResponse,
    summary="执行制裁筛查",
    description="对客户信息进行实时制裁名单筛查，支持多种匹配算法"
)
async def perform_screening(request: ScreeningRequest):
    """
    执行制裁筛查
    
    - **customer**: 客户信息（姓名、类型、出生日期等）
    - **screening_config**: 筛查配置（可选，使用默认配置）
    """
    try:
        # 使用默认配置（如果未提供）
        config = request.screening_config or ScreeningConfig()
        
        data = await screening_service.perform_screening(
            request.customer,
            config
        )
        
        return ScreeningResponse(
            status="success",
            data=data,
            message="筛查完成"
        )
    except Exception as e:
        logger.error(f"筛查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/batch",
    response_model=BatchScreeningResponse,
    summary="批量筛查",
    description="批量对多个客户进行制裁筛查"
)
async def batch_screening(request: BatchScreeningRequest):
    """
    批量筛查
    
    - **customers**: 客户列表
    - **screening_config**: 筛查配置（可选）
    """
    try:
        config = request.screening_config or ScreeningConfig()
        results = []
        
        for customer in request.customers:
            result = await screening_service.perform_screening(customer, config)
            results.append(result)
        
        return BatchScreeningResponse(
            status="success",
            data={
                'total': len(results),
                'results': results
            },
            message=f"批量筛查完成，共 {len(results)} 条记录"
        )
    except Exception as e:
        logger.error(f"批量筛查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/history",
    response_model=ScreeningHistoryResponse,
    summary="查询筛查历史",
    description="分页查询历史筛查记录，支持风险等级过滤"
)
async def get_screening_history(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    risk_level: Optional[str] = Query(None, description="风险等级过滤")
):
    """
    查询筛查历史
    
    - **page**: 页码（从1开始）
    - **limit**: 每页数量（1-100）
    - **risk_level**: 风险等级过滤（CLEAR, LOW, MEDIUM, HIGH, CRITICAL）
    """
    try:
        data = await screening_service.get_screening_history(
            page, 
            limit, 
            risk_level
        )
        
        return ScreeningHistoryResponse(
            status="success",
            data=data
        )
    except Exception as e:
        logger.error(f"查询筛查历史失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

