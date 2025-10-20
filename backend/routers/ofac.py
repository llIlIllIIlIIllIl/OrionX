"""
OFAC API 路由
OFAC API Routes
"""

from fastapi import APIRouter, Query, HTTPException
from pathlib import Path
import json
from typing import Optional
from loguru import logger

from backend.models.schemas import (
    DownloadRequest,
    DownloadResponse,
    DownloadHistoryResponse,
    OverviewResponse,
    ValidationRequest,
    ValidationResponse,
    IngestRequest,
    IngestResponse,
    ErrorResponse,
    PartySearchRequest,
    PartySearchResponse,
    PartyDetailResponse
)
from backend.services.ofac_service import OfacService

router = APIRouter(prefix="/ofac", tags=["OFAC"])
ofac_service = OfacService()
@router.post(
    "/import/run",
    summary="触发OFAC导入工作流",
    description="清库+下载+验证+解析+入库+审计"
)
async def run_ofac_import():
    """
    触发完整的 OFAC 数据导入工作流
    
    步骤:
    1. 下载最新 OFAC 数据
    2. 解压并验证（XSD/记录数/必填字段）
    3. 解析 Enhanced XML
    4. 批量入库（带事务）
    5. 生成审计报告
    
    Returns:
        dict: {"status": "success", "data": 工作流结果}
    """
    try:
        from src.modules.ofac_workflow import OFACWorkflow
        wf = OFACWorkflow()
        result = wf.run_full_workflow(validate_xsd=True)
        return {"status": "success", "data": result}
    except Exception as e:
        logger.error(f"运行导入工作流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))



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
    "/download/progress",
    summary="获取下载进度",
    description="读取 data/ofac/download_progress.json 返回当前下载进度（若无则返回空进行中状态）"
)
async def get_download_progress():
    try:
        progress_path = Path("data/ofac/download_progress.json")
        if not progress_path.exists():
            return {"status": "success", "data": {"running": False}}
        data = json.loads(progress_path.read_text(encoding="utf-8"))
        data["running"] = True
        return {"status": "success", "data": data}
    except Exception as e:
        logger.error(f"读取下载进度失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/overview",
    response_model=OverviewResponse,
    summary="OFAC 概览分页查询",
    description="查询 ofac_sdn_overview 视图，支持关键词、类型、项目、国家筛选"
)
async def get_overview(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=200, description="每页数量"),
    keyword: Optional[str] = Query(None, description="关键词（名称模糊）"),
    sdn_type: Optional[str] = Query(None, description="类型（entity/individual）"),
    program: Optional[str] = Query(None, description="制裁项目（模糊）"),
    country: Optional[str] = Query(None, description="国家（精确）")
):
    try:
        data = await ofac_service.get_overview(page, limit, keyword, sdn_type, program, country)
        return OverviewResponse(status="success", data=data)
    except Exception as e:
        logger.error(f"获取概览失败: {e}")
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


@router.post(
    "/parties/search",
    response_model=PartySearchResponse,
    summary="全文搜索 Parties",
    description="使用全文索引搜索OFAC实体（支持多数据源聚合查询）"
)
async def search_parties(request: PartySearchRequest):
    """
    全文搜索 Parties
    
    - **query**: 搜索关键词（必填）
    - **data_source**: 数据源过滤（可选）: SDN_ENHANCED/SDN_ADVANCED/CONSOLIDATED
    - **list_type**: 列表类型过滤（可选）: SDN/CONSOLIDATED
    - **party_type**: 实体类型过滤（可选）: individual/entity/vessel
    - **limit**: 返回结果数量限制（1-100，默认20）
    - **offset**: 结果偏移量（默认0）
    
    返回按相关性排序的实体列表
    """
    try:
        data = await ofac_service.search_parties(request)
        return PartySearchResponse(
            status="success",
            data=data,
            message=f"找到 {data.total} 条匹配结果"
        )
    except Exception as e:
        logger.error(f"搜索 parties 失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/parties/{party_id}",
    response_model=PartyDetailResponse,
    summary="获取 Party 详情",
    description="获取指定Party的完整信息（包括地点、证件、关系等）"
)
async def get_party_detail(party_id: int):
    """
    获取 Party 详情
    
    - **party_id**: Party ID
    
    返回包含基本信息、地点、证件、关系等的完整信息
    """
    try:
        data = await ofac_service.get_party_detail(party_id)
        if not data:
            raise HTTPException(status_code=404, detail=f"Party ID {party_id} 不存在")
        return PartyDetailResponse(
            status="success",
            data=data,
            message="获取详情成功"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取 party 详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

