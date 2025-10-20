"""
数据备份 API 路由
Data Backup API Routes
"""

from fastapi import APIRouter, Query, HTTPException, UploadFile, File
from loguru import logger
from typing import Optional, List, Dict, Any
from pathlib import Path

from src.modules.backup_service import backup_service

router = APIRouter(prefix="/backup", tags=["Backup"])


@router.post(
    "/create/full",
    summary="创建完整备份",
    description="创建包含数据库、配置文件和日志的完整备份"
)
async def create_full_backup(
    backup_name: Optional[str] = Query(None, description="备份名称，如果不提供则自动生成")
):
    """
    创建完整备份
    
    - **backup_name**: 备份名称（可选）
    
    Returns:
        dict: 备份结果
    """
    try:
        result = backup_service.create_full_backup(backup_name)
        
        return {
            "status": "success",
            "data": result,
            "message": "完整备份创建成功"
        }
    except Exception as e:
        logger.error(f"创建完整备份失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/create/database",
    summary="创建数据库备份",
    description="创建仅包含数据库的备份"
)
async def create_database_backup(
    backup_name: Optional[str] = Query(None, description="备份名称，如果不提供则自动生成")
):
    """
    创建数据库备份
    
    - **backup_name**: 备份名称（可选）
    
    Returns:
        dict: 备份结果
    """
    try:
        result = backup_service.create_database_backup(backup_name)
        
        return {
            "status": "success",
            "data": result,
            "message": "数据库备份创建成功"
        }
    except Exception as e:
        logger.error(f"创建数据库备份失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/list",
    summary="列出所有备份",
    description="获取所有可用备份的列表"
)
async def list_backups():
    """
    列出所有备份
    
    Returns:
        dict: 备份列表
    """
    try:
        backups = backup_service.list_backups()
        
        return {
            "status": "success",
            "data": {
                "backups": backups,
                "total_count": len(backups)
            },
            "message": "备份列表获取成功"
        }
    except Exception as e:
        logger.error(f"获取备份列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/restore",
    summary="从备份恢复",
    description="从指定备份文件恢复数据"
)
async def restore_from_backup(
    backup_path: str,
    restore_type: str = Query("full", description="恢复类型: full/database")
):
    """
    从备份恢复数据
    
    - **backup_path**: 备份文件路径
    - **restore_type**: 恢复类型 (full/database)
    
    Returns:
        dict: 恢复结果
    """
    try:
        result = backup_service.restore_from_backup(backup_path, restore_type)
        
        return {
            "status": "success",
            "data": result,
            "message": "数据恢复成功"
        }
    except FileNotFoundError as e:
        logger.error(f"备份文件不存在: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"从备份恢复失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/upload",
    summary="上传备份文件",
    description="上传备份文件到服务器"
)
async def upload_backup(
    file: UploadFile = File(..., description="备份文件")
):
    """
    上传备份文件
    
    - **file**: 备份文件
    
    Returns:
        dict: 上传结果
    """
    try:
        # 检查文件类型
        if not file.filename.endswith(('.gz', '.tar.gz', '.sql')):
            raise HTTPException(status_code=400, detail="不支持的文件类型")
        
        # 保存文件
        backup_dir = Path("data/backups")
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = backup_dir / file.filename
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        return {
            "status": "success",
            "data": {
                "filename": file.filename,
                "file_path": str(file_path),
                "file_size": len(content)
            },
            "message": "备份文件上传成功"
        }
    except Exception as e:
        logger.error(f"上传备份文件失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/cleanup",
    summary="清理旧备份",
    description="清理指定天数前的旧备份文件"
)
async def cleanup_old_backups(
    days: int = Query(30, ge=1, le=365, description="保留天数")
):
    """
    清理旧备份
    
    - **days**: 保留天数（1-365天）
    
    Returns:
        dict: 清理结果
    """
    try:
        result = backup_service.cleanup_old_backups(days)
        
        return {
            "status": "success",
            "data": result,
            "message": f"清理{days}天前的备份完成"
        }
    except Exception as e:
        logger.error(f"清理旧备份失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/status",
    summary="获取备份状态",
    description="获取备份服务的状态信息"
)
async def get_backup_status():
    """
    获取备份状态
    
    Returns:
        dict: 备份状态信息
    """
    try:
        backups = backup_service.list_backups()
        total_size = sum(backup["size"] for backup in backups)
        
        return {
            "status": "success",
            "data": {
                "backup_count": len(backups),
                "total_size_mb": total_size / 1024 / 1024,
                "backup_directory": str(backup_service.backup_dir),
                "latest_backup": backups[0] if backups else None
            },
            "message": "备份状态获取成功"
        }
    except Exception as e:
        logger.error(f"获取备份状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
