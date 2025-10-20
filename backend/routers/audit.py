"""
审计日志API路由
Audit Logging API Routes
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from loguru import logger

from backend.services.audit_service import audit_service


router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get(
    "/logs",
    summary="获取审计日志",
    description="获取系统审计日志记录"
)
async def get_audit_logs(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(100, ge=1, le=1000, description="每页数量"),
    user_id: Optional[str] = Query(None, description="用户ID过滤"),
    action: Optional[str] = Query(None, description="操作类型过滤"),
    resource_type: Optional[str] = Query(None, description="资源类型过滤"),
    risk_level: Optional[str] = Query(None, description="风险等级过滤"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期")
):
    """
    获取审计日志
    
    - **page**: 页码（从1开始）
    - **limit**: 每页数量（1-1000）
    - **user_id**: 用户ID过滤
    - **action**: 操作类型过滤
    - **resource_type**: 资源类型过滤
    - **risk_level**: 风险等级过滤（LOW/MEDIUM/HIGH/CRITICAL）
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    
    Returns:
        dict: 审计日志列表和分页信息
    """
    try:
        result = audit_service.get_audit_logs(
            page=page,
            limit=limit,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            risk_level=risk_level,
            start_date=start_date,
            end_date=end_date
        )
        
        return {
            "status": "success",
            "data": result,
            "message": "审计日志获取成功"
        }
    except Exception as e:
        logger.error(f"获取审计日志失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/statistics",
    summary="审计统计信息",
    description="获取审计日志统计信息"
)
async def get_audit_statistics(
    days: int = Query(30, ge=1, le=365, description="统计天数")
):
    """
    获取审计统计信息
    
    - **days**: 统计天数（1-365）
    
    Returns:
        dict: 审计统计信息
    """
    try:
        result = audit_service.get_audit_statistics(days=days)
        
        return {
            "status": "success",
            "data": result,
            "message": "审计统计信息获取成功"
        }
    except Exception as e:
        logger.error(f"获取审计统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/cleanup",
    summary="清理旧审计日志",
    description="清理指定天数之前的审计日志"
)
async def cleanup_audit_logs(
    days: int = Query(365, ge=30, le=3650, description="保留天数")
):
    """
    清理旧审计日志
    
    - **days**: 保留天数（30-3650天）
    
    Returns:
        dict: 清理结果
    """
    try:
        result = audit_service.cleanup_old_logs(days=days)
        
        return {
            "status": "success",
            "data": result,
            "message": f"审计日志清理完成，删除了{result['deleted_count']}条记录"
        }
    except Exception as e:
        logger.error(f"清理审计日志失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/actions",
    summary="获取操作类型列表",
    description="获取所有可用的操作类型"
)
async def get_audit_actions():
    """
    获取操作类型列表
    
    Returns:
        dict: 操作类型列表
    """
    try:
        actions = [
            "SCREENING_PERFORMED",
            "BATCH_SCREENING_PERFORMED", 
            "FIFTY_PERCENT_RULE_CHECK",
            "DATA_IMPORT",
            "USER_LOGIN",
            "USER_LOGOUT",
            "USER_REGISTER",
            "DATA_BACKUP",
            "DATA_RESTORE",
            "SYSTEM_CONFIG_CHANGE",
            "PERMISSION_CHANGE",
            "DATA_EXPORT"
        ]
        
        return {
            "status": "success",
            "data": {
                "actions": actions,
                "count": len(actions)
            },
            "message": "操作类型列表获取成功"
        }
    except Exception as e:
        logger.error(f"获取操作类型列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/risk-levels",
    summary="获取风险等级列表",
    description="获取所有可用的风险等级"
)
async def get_risk_levels():
    """
    获取风险等级列表
    
    Returns:
        dict: 风险等级列表
    """
    try:
        risk_levels = [
            {"level": "LOW", "description": "低风险", "color": "green"},
            {"level": "MEDIUM", "description": "中风险", "color": "yellow"},
            {"level": "HIGH", "description": "高风险", "color": "orange"},
            {"level": "CRITICAL", "description": "严重风险", "color": "red"}
        ]
        
        return {
            "status": "success",
            "data": {
                "risk_levels": risk_levels,
                "count": len(risk_levels)
            },
            "message": "风险等级列表获取成功"
        }
    except Exception as e:
        logger.error(f"获取风险等级列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
