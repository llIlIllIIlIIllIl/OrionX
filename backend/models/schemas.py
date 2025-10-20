"""
API Request/Response Schemas
API 请求/响应模型定义
"""

from datetime import datetime, date
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict


# ============================================================================
# 枚举类型
# ============================================================================

class DataType(str, Enum):
    """OFAC 数据类型"""
    SDN_ENHANCED = "sdn_enhanced"
    SDN_ADVANCED = "sdn_advanced"
    CONSOLIDATED = "consolidated"


class ValidationType(str, Enum):
    """验证类型"""
    XSD = "xsd"
    INTEGRITY = "integrity"
    BOTH = "both"


class CustomerType(str, Enum):
    """客户类型"""
    INDIVIDUAL = "individual"
    ENTITY = "entity"
    VESSEL = "vessel"


class RiskLevel(str, Enum):
    """风险等级"""
    CLEAR = "CLEAR"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class DownloadStatus(str, Enum):
    """下载状态"""
    SUCCESS = "success"
    FAILED = "failed"
    IN_PROGRESS = "in_progress"


# ============================================================================
# 通用响应模型
# ============================================================================

class BaseResponse(BaseModel):
    """基础响应模型"""
    status: str = Field(..., description="响应状态: success 或 error")
    message: Optional[str] = Field(None, description="响应消息")
    
    model_config = ConfigDict(from_attributes=True)


class ErrorDetail(BaseModel):
    """错误详情"""
    code: str = Field(..., description="错误代码")
    message: str = Field(..., description="错误消息")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详细信息")


class ErrorResponse(BaseResponse):
    """错误响应"""
    status: str = "error"
    error: ErrorDetail


# ============================================================================
# OFAC 相关模型
# ============================================================================

class DownloadRequest(BaseModel):
    """OFAC 数据下载请求"""
    data_type: DataType = Field(..., description="数据类型")
    validate: bool = Field(True, description="是否进行验证")
    auto_load: bool = Field(True, description="是否自动入库")


class DownloadData(BaseModel):
    """下载数据"""
    download_id: int
    file_name: str
    file_size: int
    md5_hash: str
    download_time: datetime
    record_count: Optional[int] = None
    validation_status: Optional[str] = None


class DownloadResponse(BaseResponse):
    """下载响应"""
    status: str = "success"
    data: DownloadData


class DownloadHistoryItem(BaseModel):
    """下载历史项"""
    id: int
    file_name: str
    file_size: int
    download_time: datetime
    status: str
    record_count: Optional[int] = None


class DownloadHistoryData(BaseModel):
    """下载历史数据"""
    total: int
    page: int
    limit: int
    downloads: List[DownloadHistoryItem]


class DownloadHistoryResponse(BaseResponse):
    """下载历史响应"""
    status: str = "success"
    data: DownloadHistoryData


class ValidationRequest(BaseModel):
    """验证请求"""
    file_path: str = Field(..., description="文件路径")
    validation_type: ValidationType = Field(ValidationType.BOTH, description="验证类型")


class ValidationData(BaseModel):
    """验证数据"""
    validation_status: bool
    errors: List[str]
    record_count: Optional[int] = None


class ValidationResponse(BaseResponse):
    """验证响应"""
    status: str = "success"
    data: ValidationData


class IngestRequest(BaseModel):
    """入库请求"""
    file_path: str = Field(..., description="文件路径")
    clear_existing: bool = Field(False, description="是否清空现有数据")


class IngestData(BaseModel):
    """入库数据"""
    loaded_count: int
    duration: float


class IngestResponse(BaseResponse):
    """入库响应"""
    status: str = "success"
    data: IngestData


# ============================================================================
# 筛查相关模型
# ============================================================================

class Customer(BaseModel):
    """客户信息"""
    name: str = Field(..., description="客户姓名")
    type: CustomerType = Field(..., description="客户类型")
    date_of_birth: Optional[date] = Field(None, description="出生日期")
    nationality: Optional[str] = Field(None, description="国籍")
    id_number: Optional[str] = Field(None, description="证件号码")
    address: Optional[str] = Field(None, description="地址")


class ScreeningConfig(BaseModel):
    """筛查配置"""
    match_threshold: int = Field(85, ge=0, le=100, description="匹配阈值")
    enable_fuzzy: bool = Field(True, description="启用模糊匹配")
    enable_phonetic: bool = Field(True, description="启用语音匹配")
    check_50_percent_rule: bool = Field(True, description="检查50%规则")


class ScreeningRequest(BaseModel):
    """筛查请求"""
    customer: Customer
    screening_config: Optional[ScreeningConfig] = None


class ScreeningMatch(BaseModel):
    """筛查匹配项"""
    sdn_uid: int
    sdn_name: str
    match_score: float
    match_type: str
    sdn_type: str
    programs: List[str]
    additional_info: Optional[Dict[str, Any]] = None


class FiftyPercentCheck(BaseModel):
    """50%规则检查"""
    applicable: bool
    blocked_ownership: List[Dict[str, Any]]


class ScreeningData(BaseModel):
    """筛查数据"""
    screening_id: str
    customer_name: str
    screening_time: datetime
    risk_level: RiskLevel
    match_found: bool
    matches: List[ScreeningMatch]
    fifty_percent_check: FiftyPercentCheck


class ScreeningResponse(BaseResponse):
    """筛查响应"""
    status: str = "success"
    data: ScreeningData


class BatchScreeningRequest(BaseModel):
    """批量筛查请求"""
    customers: List[Customer] = Field(..., description="客户列表")
    screening_config: Optional[ScreeningConfig] = None


class BatchScreeningData(BaseModel):
    """批量筛查数据"""
    total: int
    results: List[ScreeningData]


class BatchScreeningResponse(BaseResponse):
    """批量筛查响应"""
    status: str = "success"
    data: BatchScreeningData


class ScreeningHistoryResponse(BaseResponse):
    """筛查历史响应"""
    status: str = "success"
    data: Dict[str, Any]


# ============================================================================
# SDN 相关模型
# ============================================================================

class SdnEntry(BaseModel):
    """SDN 条目"""
    uid: int
    first_name: Optional[str]
    last_name: str
    title: Optional[str]
    sdn_type: str
    programs: List[str]
    remarks: Optional[str]


class SdnEntriesData(BaseModel):
    """SDN 条目列表数据"""
    total: int
    page: int
    limit: int
    entries: List[SdnEntry]


class SdnEntriesResponse(BaseResponse):
    """SDN 条目列表响应"""
    status: str = "success"
    data: SdnEntriesData


# ============================================================================
# 概览视图模型（ofac_sdn_overview）
# ============================================================================

class OverviewItem(BaseModel):
    """概览行"""
    uid: int
    full_name: str
    sdn_type: str
    alias_count: int
    address_count: int
    programs: str


class OverviewData(BaseModel):
    """概览数据"""
    total: int
    page: int
    limit: int
    items: List[OverviewItem]


class OverviewResponse(BaseResponse):
    """概览响应"""
    status: str = "success"
    data: OverviewData


class SdnDetailResponse(BaseResponse):
    """SDN 详情响应"""
    status: str = "success"
    data: Dict[str, Any]


# ============================================================================
# 系统相关模型
# ============================================================================

class DatabaseStats(BaseModel):
    """数据库统计"""
    total_sdn_entries: int
    last_update: Optional[datetime]
    entries_by_type: Dict[str, int]
    entries_by_program: Dict[str, int]


class DatabaseStatsResponse(BaseResponse):
    """数据库统计响应"""
    status: str = "success"
    data: DatabaseStats


class HealthData(BaseModel):
    """健康检查数据"""
    status: str
    database: str
    version: str
    uptime: int


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    database: str
    version: str
    uptime: int


# ============================================================================
# Parties 全文搜索模型
# ============================================================================

class PartySearchRequest(BaseModel):
    """Parties 搜索请求"""
    query: str = Field(..., description="搜索关键词", min_length=1)
    data_source: Optional[str] = Field(None, description="数据源过滤: SDN_ENHANCED/SDN_ADVANCED/CONSOLIDATED")
    list_type: Optional[str] = Field(None, description="列表类型过滤: SDN/CONSOLIDATED")
    party_type: Optional[str] = Field(None, description="实体类型过滤: individual/entity/vessel")
    limit: int = Field(20, ge=1, le=100, description="返回结果数量限制")
    offset: int = Field(0, ge=0, description="结果偏移量")


class PartySearchItem(BaseModel):
    """Parties 搜索结果项"""
    id: int
    party_type: str
    primary_name: str
    data_source: str
    list_type: str
    external_ref: str
    publication_date: Optional[datetime]
    rank: Optional[float] = Field(None, description="相关性排名")
    
    model_config = ConfigDict(from_attributes=True)


class PartySearchData(BaseModel):
    """Parties 搜索结果数据"""
    total: int
    query: str
    items: List[PartySearchItem]
    offset: int
    limit: int


class PartySearchResponse(BaseResponse):
    """Parties 搜索响应"""
    status: str = "success"
    data: PartySearchData


class PartyDetailResponse(BaseResponse):
    """Party 详情响应"""
    status: str = "success"
    data: Dict[str, Any]

