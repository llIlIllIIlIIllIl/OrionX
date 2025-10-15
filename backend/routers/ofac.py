"""
OFAC API 路由
OFAC API Routes
"""

from fastapi import APIRouter, Query, HTTPException
from loguru import logger

from backend.models.schemas import (
    DownloadRequest,
    DownloadResponse,
    DownloadHistoryResponse,
    ValidationRequest,
    ValidationResponse,
    IngestRequest,
    IngestResponse,
    ErrorResponse
)
from backend.services.ofac_service import OfacService

router = APIRouter(prefix="/ofac", tags=["OFAC"])
ofac_service = OfacService()


@router.post(
    "/download",
    response_model=DownloadResponse,
    summary="下载 OFAC 数据",
    description="下载并可选验证、入库 OFAC 制裁名单数据"
)
async def download_ofac_data(request: DownloadRequest):
    """
    下载 OFAC 数据
    
    - **data_type**: 数据类型（sdn_enhanced, sdn_advanced, consolidated）
    - **validate**: 是否进行 XSD 验证
    - **auto_load**: 是否自动解析入库
    """
    try:
        data = await ofac_service.download_ofac_data(request)
        return DownloadResponse(
            status="success",
            data=data,
            message="OFAC数据下载成功"
        )
    except Exception as e:
        logger.error(f"下载 OFAC 数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/downloads",
    response_model=DownloadHistoryResponse,
    summary="查询下载历史",
    description="分页查询 OFAC 数据下载历史记录"
)
async def get_download_history(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量")
):
    """
    查询下载历史
    
    - **page**: 页码（从1开始）
    - **limit**: 每页数量（1-100）
    """
    try:
        data = await ofac_service.get_download_history(page, limit)
        return DownloadHistoryResponse(
            status="success",
            data=data
        )
    except Exception as e:
        logger.error(f"查询下载历史失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/validate",
    response_model=ValidationResponse,
    summary="验证 OFAC 数据",
    description="使用 XSD 架构验证 OFAC XML 数据的完整性和准确性"
)
async def validate_ofac_data(request: ValidationRequest):
    """
    验证 OFAC 数据
    
    - **file_path**: XML 文件路径
    - **validation_type**: 验证类型（xsd, integrity, both）
    """
    try:
        data = await ofac_service.validate_ofac_data(
            request.file_path,
            request.validation_type
        )
        return ValidationResponse(
            status="success",
            data=data,
            message="验证完成"
        )
    except Exception as e:
        logger.error(f"验证 OFAC 数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/ingest",
    response_model=IngestResponse,
    summary="解析并入库 OFAC 数据",
    description="解析 OFAC XML 数据并批量入库到 PostgreSQL"
)
async def ingest_ofac_data(request: IngestRequest):
    """
    解析并入库 OFAC 数据
    
    - **file_path**: XML 文件路径
    - **clear_existing**: 是否清空现有数据
    """
    try:
        data = await ofac_service.ingest_ofac_data(
            request.file_path,
            request.clear_existing
        )
        return IngestResponse(
            status="success",
            data=data,
            message=f"成功入库 {data.loaded_count} 条记录"
        )
    except Exception as e:
        logger.error(f"入库 OFAC 数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

