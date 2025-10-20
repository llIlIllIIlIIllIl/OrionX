"""
制裁筛查 API 路由
Sanctions Screening API Routes
"""

from fastapi import APIRouter, Query, HTTPException
from loguru import logger
from typing import Optional, List, Dict, Any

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
from src.modules.fifty_percent_rule import FiftyPercentRuleChecker, FiftyPercentResult
from src.modules.batch_screening import BatchScreeningService, BatchScreeningRequest

router = APIRouter(prefix="/screening", tags=["Screening"])
screening_service = ScreeningService()
batch_screening_service = BatchScreeningService()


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


@router.post(
    "/fifty-percent-rule",
    summary="50%规则检查",
    description="检查实体是否被SDN实体控制50%或以上所有权"
)
async def check_fifty_percent_rule(
    entity_name: str,
    entity_type: str = "entity"
):
    """
    执行50%规则检查
    
    - **entity_name**: 实体名称
    - **entity_type**: 实体类型 (entity/individual)
    
    Returns:
        dict: 50%规则检查结果
    """
    try:
        checker = FiftyPercentRuleChecker()
        result = checker.check_entity_ownership(entity_name, entity_type)
        
        return {
            "status": "success",
            "data": {
                "entity_name": entity_name,
                "entity_type": entity_type,
                "is_applicable": result.is_applicable,
                "is_blocked": result.is_blocked,
                "total_ownership": result.total_ownership,
                "blocked_owners": [
                    {
                        "name": owner.owner_name,
                        "uid": owner.owner_uid,
                        "percentage": owner.ownership_percentage,
                        "type": owner.ownership_type,
                        "path": owner.ownership_path
                    } for owner in result.blocked_owners
                ],
                "ownership_chain": result.ownership_chain
            },
            "message": "50%规则检查完成"
        }
    except Exception as e:
        logger.error(f"50%规则检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/fifty-percent-rule/batch",
    summary="批量50%规则检查",
    description="批量检查多个实体的50%规则合规性"
)
async def batch_check_fifty_percent_rule(
    entities: List[Dict[str, Any]]
):
    """
    批量执行50%规则检查
    
    - **entities**: 实体列表，每个实体包含 name 和 type 字段
    
    Returns:
        dict: 批量检查结果和合规报告
    """
    try:
        checker = FiftyPercentRuleChecker()
        results = checker.check_batch_entities(entities)
        report = checker.generate_compliance_report(results)
        
        return {
            "status": "success",
            "data": {
                "results": [
                    {
                        "entity_name": entities[i].get('name', ''),
                        "entity_type": entities[i].get('type', 'entity'),
                        "is_applicable": result.is_applicable,
                        "is_blocked": result.is_blocked,
                        "total_ownership": result.total_ownership,
                        "blocked_owners": [
                            {
                                "name": owner.owner_name,
                                "percentage": owner.ownership_percentage,
                                "type": owner.ownership_type
                            } for owner in result.blocked_owners
                        ]
                    } for i, result in enumerate(results)
                ],
                "compliance_report": report
            },
            "message": "批量50%规则检查完成"
        }
    except Exception as e:
        logger.error(f"批量50%规则检查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/batch",
    summary="批量筛查",
    description="对多个客户进行批量制裁名单筛查"
)
async def batch_screening(
    customers: List[Dict[str, Any]],
    screening_config: Optional[Dict[str, Any]] = None,
    include_fifty_percent_rule: bool = True,
    max_workers: int = 5,
    timeout_seconds: int = 300
):
    """
    批量筛查
    
    - **customers**: 客户列表，每个客户包含 name 和 type 字段
    - **screening_config**: 筛查配置（可选）
    - **include_fifty_percent_rule**: 是否包含50%规则检查
    - **max_workers**: 最大并发工作线程数
    - **timeout_seconds**: 超时时间（秒）
    
    Returns:
        dict: 批量筛查结果
    """
    try:
        request = BatchScreeningRequest(
            customers=customers,
            screening_config=screening_config,
            include_fifty_percent_rule=include_fifty_percent_rule,
            max_workers=max_workers,
            timeout_seconds=timeout_seconds
        )
        
        result = await batch_screening_service.process_batch_screening(request)
        
        return {
            "status": "success",
            "data": {
                "batch_id": result.batch_id,
                "total_customers": result.total_customers,
                "processed_customers": result.processed_customers,
                "successful_screenings": result.successful_screenings,
                "failed_screenings": result.failed_screenings,
                "matches_found": result.matches_found,
                "blocked_entities": result.blocked_entities,
                "processing_time_seconds": result.processing_time_seconds,
                "summary": result.summary,
                "created_at": result.created_at.isoformat()
            },
            "message": "批量筛查完成"
        }
    except Exception as e:
        logger.error(f"批量筛查失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/batch/history",
    summary="批量筛查历史",
    description="获取批量筛查历史记录"
)
async def get_batch_screening_history(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态过滤")
):
    """
    获取批量筛查历史
    
    - **page**: 页码（从1开始）
    - **limit**: 每页数量（1-100）
    - **status**: 状态过滤（processing/completed/failed）
    
    Returns:
        dict: 批量筛查历史
    """
    try:
        result = await batch_screening_service.get_batch_history(page, limit, status)
        
        return {
            "status": "success",
            "data": result,
            "message": "批量筛查历史获取成功"
        }
    except Exception as e:
        logger.error(f"获取批量筛查历史失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/batch/{batch_id}",
    summary="批量筛查详情",
    description="获取指定批量筛查的详细信息"
)
async def get_batch_screening_details(batch_id: str):
    """
    获取批量筛查详情
    
    - **batch_id**: 批量筛查ID
    
    Returns:
        dict: 批量筛查详情
    """
    try:
        result = await batch_screening_service.get_batch_details(batch_id)
        
        return {
            "status": "success",
            "data": result,
            "message": "批量筛查详情获取成功"
        }
    except ValueError as e:
        logger.error(f"批量筛查记录不存在: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"获取批量筛查详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

