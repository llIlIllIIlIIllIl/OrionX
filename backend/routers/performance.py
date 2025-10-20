"""
性能监控 API 路由
Performance Monitoring API Routes
"""

from fastapi import APIRouter, Query, HTTPException
from loguru import logger
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from backend.services.performance_service import performance_monitor
from backend.database.connection import db_manager

router = APIRouter(prefix="/performance", tags=["Performance"])


@router.get(
    "/metrics/current",
    summary="获取当前性能指标",
    description="获取系统当前的性能指标"
)
async def get_current_metrics():
    """
    获取当前性能指标
    
    Returns:
        dict: 当前性能指标
    """
    try:
        metrics = performance_monitor.get_current_metrics()
        
        return {
            "status": "success",
            "data": metrics,
            "message": "当前性能指标获取成功"
        }
    except Exception as e:
        logger.error(f"获取当前性能指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/metrics/summary",
    summary="获取性能指标摘要",
    description="获取指定时间段的性能指标摘要"
)
async def get_metrics_summary(
    hours: int = Query(1, ge=1, le=24, description="时间范围（小时）")
):
    """
    获取性能指标摘要
    
    - **hours**: 时间范围（1-24小时）
    
    Returns:
        dict: 性能指标摘要
    """
    try:
        summary = performance_monitor.get_metrics_summary(hours)
        
        return {
            "status": "success",
            "data": summary,
            "message": f"最近{hours}小时性能指标摘要"
        }
    except Exception as e:
        logger.error(f"获取性能指标摘要失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/metrics/history",
    summary="获取历史性能指标",
    description="获取历史性能指标数据"
)
async def get_metrics_history(
    hours: int = Query(24, ge=1, le=168, description="时间范围（小时）"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数")
):
    """
    获取历史性能指标
    
    - **hours**: 时间范围（1-168小时，即1周）
    - **limit**: 返回记录数（1-1000）
    
    Returns:
        dict: 历史性能指标数据
    """
    try:
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with db_manager.get_cursor() as cur:
            # 获取系统性能指标
            cur.execute("""
                SELECT 
                    timestamp,
                    cpu_percent,
                    memory_percent,
                    memory_used_mb,
                    memory_available_mb,
                    disk_usage_percent,
                    disk_free_gb,
                    active_connections,
                    response_time_ms,
                    requests_per_minute,
                    error_rate
                FROM performance_metrics 
                WHERE timestamp >= %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (cutoff_time, limit))
            
            system_metrics = cur.fetchall()
            
            # 获取数据库性能指标
            cur.execute("""
                SELECT 
                    timestamp,
                    total_connections,
                    active_connections,
                    idle_connections,
                    database_size_mb,
                    table_count,
                    index_count,
                    slow_queries,
                    deadlocks
                FROM database_metrics 
                WHERE timestamp >= %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (cutoff_time, limit))
            
            db_metrics = cur.fetchall()
        
        return {
            "status": "success",
            "data": {
                "system_metrics": system_metrics,
                "database_metrics": db_metrics,
                "time_range_hours": hours,
                "record_count": len(system_metrics)
            },
            "message": f"历史性能指标数据（最近{hours}小时）"
        }
    except Exception as e:
        logger.error(f"获取历史性能指标失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/monitoring/start",
    summary="启动性能监控",
    description="启动系统性能监控"
)
async def start_monitoring(
    interval: int = Query(60, ge=30, le=3600, description="监控间隔（秒）")
):
    """
    启动性能监控
    
    - **interval**: 监控间隔（30-3600秒）
    
    Returns:
        dict: 启动结果
    """
    try:
        performance_monitor.start_monitoring(interval)
        
        return {
            "status": "success",
            "data": {
                "monitoring": True,
                "interval_seconds": interval
            },
            "message": f"性能监控已启动，间隔: {interval}秒"
        }
    except Exception as e:
        logger.error(f"启动性能监控失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/monitoring/stop",
    summary="停止性能监控",
    description="停止系统性能监控"
)
async def stop_monitoring():
    """
    停止性能监控
    
    Returns:
        dict: 停止结果
    """
    try:
        performance_monitor.stop_monitoring()
        
        return {
            "status": "success",
            "data": {
                "monitoring": False
            },
            "message": "性能监控已停止"
        }
    except Exception as e:
        logger.error(f"停止性能监控失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/monitoring/status",
    summary="获取监控状态",
    description="获取性能监控的当前状态"
)
async def get_monitoring_status():
    """
    获取监控状态
    
    Returns:
        dict: 监控状态
    """
    try:
        return {
            "status": "success",
            "data": {
                "monitoring": performance_monitor.monitoring,
                "uptime_seconds": (datetime.now() - performance_monitor.start_time).total_seconds(),
                "request_count": performance_monitor.request_count,
                "error_count": performance_monitor.error_count,
                "current_metrics": performance_monitor.get_current_metrics()
            },
            "message": "监控状态获取成功"
        }
    except Exception as e:
        logger.error(f"获取监控状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/alerts",
    summary="获取性能告警",
    description="获取系统性能告警信息"
)
async def get_performance_alerts():
    """
    获取性能告警
    
    Returns:
        dict: 性能告警信息
    """
    try:
        # 获取最近1小时的指标
        summary = performance_monitor.get_metrics_summary(1)
        
        alerts = []
        
        # CPU告警
        if summary.get('avg_cpu_percent', 0) > 80:
            alerts.append({
                "type": "cpu_high",
                "level": "warning",
                "message": f"CPU使用率过高: {summary.get('avg_cpu_percent', 0):.1f}%",
                "threshold": 80
            })
        
        # 内存告警
        if summary.get('avg_memory_percent', 0) > 85:
            alerts.append({
                "type": "memory_high",
                "level": "warning",
                "message": f"内存使用率过高: {summary.get('avg_memory_percent', 0):.1f}%",
                "threshold": 85
            })
        
        # 响应时间告警
        if summary.get('avg_response_time_ms', 0) > 2000:
            alerts.append({
                "type": "response_time_high",
                "level": "warning",
                "message": f"响应时间过长: {summary.get('avg_response_time_ms', 0):.1f}ms",
                "threshold": 2000
            })
        
        # 错误率告警
        if summary.get('avg_error_rate', 0) > 5:
            alerts.append({
                "type": "error_rate_high",
                "level": "critical",
                "message": f"错误率过高: {summary.get('avg_error_rate', 0):.1f}%",
                "threshold": 5
            })
        
        return {
            "status": "success",
            "data": {
                "alerts": alerts,
                "alert_count": len(alerts),
                "summary": summary
            },
            "message": "性能告警获取成功"
        }
    except Exception as e:
        logger.error(f"获取性能告警失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
