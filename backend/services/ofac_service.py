"""
OFAC 数据管理服务
OFAC Data Management Service
"""

from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger

from backend.database.connection import db_manager
from backend.core.config import get_value
from backend.models.schemas import (
    DownloadRequest,
    DownloadData,
    DownloadHistoryData,
    DownloadHistoryItem,
    OverviewData,
    OverviewItem,
    ValidationData,
    IngestData,
    PartySearchData,
    PartySearchItem,
    PartySearchRequest
)

# OFAC 数据处理模块
from src.modules.ofac_downloader import OFACDownloader
from src.modules.ofac_validator import OFACValidator
from src.modules.ofac_parser_enhanced import OFACEnhancedXMLParser
from src.modules.ofac_loader_pg import OFACDataLoaderPG


OVERVIEW_SELECT_COLUMNS = (
    "uid, full_name, sdn_type, alias_count, address_count, programs"
)


class OfacService:
    """OFAC 数据服务"""
    
    def __init__(self):
        """初始化 OFAC 服务"""
        self.db = db_manager
    
    def _build_overview_where(self,
                              keyword: Optional[str],
                              sdn_type: Optional[str],
                              program: Optional[str],
                              country: Optional[str]) -> tuple:
        """构造 ofac_sdn_overview 的 WHERE 子句与参数"""
        wheres: List[str] = []
        params: List[str] = []
        if keyword:
            wheres.append("LOWER(full_name) LIKE LOWER(%s)")
            params.append(f"%{keyword}%")
        if sdn_type:
            wheres.append("sdn_type = %s")
            params.append(sdn_type)
        if program:
            wheres.append("programs ILIKE %s")
            params.append(f"%{program}%")
        if country:
            wheres.append("EXISTS (SELECT 1 FROM ofac_sdn_addresses ad WHERE ad.sdn_uid = v.uid AND ad.country = %s)")
            params.append(country)
        where_sql = (" WHERE " + " AND ".join(wheres)) if wheres else ""
        return where_sql, params

    async def get_overview(self, page: int = 1, limit: int = 20,
                           keyword: Optional[str] = None,
                           sdn_type: Optional[str] = None,
                           program: Optional[str] = None,
                           country: Optional[str] = None) -> OverviewData:
        """分页查询 ofac_sdn_overview 视图"""
        offset = (page - 1) * limit
        where_sql, params = self._build_overview_where(keyword, sdn_type, program, country)

        with self.db.get_cursor() as cur:
            count_sql = "SELECT COUNT(*) FROM ofac_sdn_overview v" + where_sql
            cur.execute(count_sql, tuple(params))
            row = cur.fetchone()
            if isinstance(row, dict):
                total = row.get('count') or list(row.values())[0]
            else:
                total = row[0]

        with self.db.get_cursor() as cur:
            list_sql = (
                "\n                SELECT " + OVERVIEW_SELECT_COLUMNS + "\n"
                "                FROM ofac_sdn_overview v\n"
            ) + where_sql + (
                "\n                ORDER BY uid\n"
                "                LIMIT %s OFFSET %s\n"
            )
            cur.execute(list_sql, tuple(params + [limit, offset]))
            rows = cur.fetchall()
            items = [OverviewItem(
                uid=r[0], full_name=r[1], sdn_type=r[2], alias_count=r[3], address_count=r[4], programs=r[5]
            ) if not isinstance(r, dict) else OverviewItem(**r) for r in rows]

        return OverviewData(total=total, page=page, limit=limit, items=items)

    async def download_ofac_data(self, request: DownloadRequest) -> DownloadData:
        """
        下载 OFAC 数据（调用下载器并记录下载日志）
        
        Args:
            request: 下载请求
        
        Returns:
            下载数据
        """
        logger.info(f"开始下载 OFAC 数据: {request.data_type}")

        downloader = OFACDownloader()
        result = downloader.download_and_extract()
        if not result:
            logger.error("OFAC 数据下载失败")
            raise ValueError("OFAC 数据下载失败")

        # 可选：执行快速验证（仅记录状态，不抛错）
        validation_status = None
        if request.validate:
            try:
                validator = OFACValidator()
                validation = validator.validate_all(result['xml_path'], xsd_type='enhanced')
                validation_status = 'passed' if validation.get('overall_pass') else 'failed'
            except Exception as e:
                logger.warning(f"验证步骤出现异常（不阻断下载响应）: {e}")
                validation_status = 'error'

        # 记录到数据库
        with self.db.get_cursor() as cur:
            cur.execute(
                """
                INSERT INTO ofac_download_log (
                    file_name, file_size, file_path,
                    download_time, record_count, md5_hash, status, error_message, validation_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    result.get('file_name') or (result['xml_path'].name if result.get('xml_path') else ''),
                    int(result.get('file_size', 0)),
                    str(result.get('file_path') or result.get('xml_path')),
                    result.get('download_time') or datetime.now(),
                    result.get('record_count', None),
                    result.get('md5'),
                    result.get('status', 'success'),
                    result.get('error_message'),
                    validation_status,
                )
            )
            row = cur.fetchone()
            download_id = row['id'] if isinstance(row, dict) else row[0]

        # 可选：自动入库（异步调用可在后续实现；此处同步简单实现）
        if request.auto_load:
            try:
                await self.ingest_ofac_data(str(result.get('xml_path')), clear_existing=False)
            except Exception as e:
                logger.warning(f"自动入库失败（忽略，不阻断下载响应）: {e}")

        return DownloadData(
            download_id=download_id,
            file_name=result.get('file_name') or (result['xml_path'].name if result.get('xml_path') else ''),
            file_size=int(result.get('file_size', 0)),
            md5_hash=result.get('md5') or '',
            download_time=result.get('download_time') or datetime.now(),
            record_count=result.get('record_count'),
            validation_status=validation_status,
        )
    
    async def get_download_history(
        self, 
        page: int = 1, 
        limit: int = 20
    ) -> DownloadHistoryData:
        """
        获取下载历史
        
        Args:
            page: 页码
            limit: 每页数量
        
        Returns:
            下载历史数据
        """
        offset = (page - 1) * limit
        
        with self.db.get_cursor() as cur:
            # 获取总数
            cur.execute("SELECT COUNT(*) as count FROM ofac_download_log")
            total = cur.fetchone()['count']
            
            # 获取分页数据
            cur.execute("""
                SELECT 
                    id, file_name, file_size, download_time, 
                    status, record_count
                FROM ofac_download_log
                ORDER BY download_time DESC
                LIMIT %s OFFSET %s
            """, (limit, offset))
            
            downloads = [DownloadHistoryItem(**row) for row in cur.fetchall()]
        
        return DownloadHistoryData(
            total=total,
            page=page,
            limit=limit,
            downloads=downloads
        )
    
    async def validate_ofac_data(
        self, 
        file_path: str, 
        validation_type: str
    ) -> ValidationData:
        """
        验证 OFAC 数据（XSD/完整性/或两者）
        """
        logger.info(f"验证 OFAC 数据: {file_path}, 类型: {validation_type}")

        validator = OFACValidator()

        overall_status = True
        errors: List[str] = []
        record_count: Optional[int] = None

        try:
            if str(validation_type).lower() == 'xsd':
                from backend.core.config import get_value
                enhanced_xsd = get_value('ofac.schemas.enhanced', 'schemas/ENHANCED_XML.xsd')
                xsd = validator.validate_with_xsd(file_path, xsd_path=enhanced_xsd)
                overall_status = bool(xsd)
            elif str(validation_type).lower() == 'integrity':
                _, record_count, integrity_ok = validator.validate_record_count(file_path)
                overall_status = bool(integrity_ok)
            else:
                # BOTH / 默认
                detail = validator.validate_all(file_path, xsd_type='enhanced')
                overall_status = bool(detail.get('overall_pass'))
                # 记录数
                rc_info = detail.get('record_count_validation', {})
                record_count = rc_info.get('actual_count')
                # 收集错误信息
                for k, v in detail.items():
                    if isinstance(v, dict) and v.get('pass') is False:
                        errors.append(f"{k} failed")
        except Exception as e:
            overall_status = False
            errors.append(str(e))

        return ValidationData(
            validation_status=overall_status,
            errors=errors,
            record_count=record_count
        )
    
    async def ingest_ofac_data(
        self, 
        file_path: str, 
        clear_existing: bool = False
    ) -> IngestData:
        """
        解析并入库 OFAC ENHANCED XML 数据
        """
        logger.info(f"入库 OFAC 数据: {file_path}, 清空现有数据: {clear_existing}")

        start_time = datetime.now()

        # 可选清库
        if clear_existing:
            with self.db.get_cursor() as cur:
                cur.execute("TRUNCATE TABLE ofac_sdn_programs, ofac_sdn_aliases_strong, ofac_sdn_aliases_weak, ofac_sdn_addresses, ofac_sdn_nationalities, ofac_sdn_citizenships, ofac_sdn_dates_of_birth, ofac_sdn_places_of_birth, ofac_sdn_ids, ofac_sdn_vessel_info RESTART IDENTITY CASCADE;")
                cur.execute("TRUNCATE TABLE ofac_sdn_entries RESTART IDENTITY CASCADE;")

        # 解析与加载
        parser = OFACEnhancedXMLParser(file_path)
        entries = parser.parse_all()
        loader = OFACDataLoaderPG()
        loaded_count = loader.load_all_sdn_data(entries)

        duration = (datetime.now() - start_time).total_seconds()

        return IngestData(
            loaded_count=int(loaded_count or 0),
            duration=duration
        )
    
    async def search_parties(self, request: PartySearchRequest) -> PartySearchData:
        """
        使用全文索引搜索 parties
        
        Args:
            request: 搜索请求参数
        
        Returns:
            搜索结果数据
        """
        logger.info(f"搜索 parties: query='{request.query}', filters={request.data_source}/{request.list_type}/{request.party_type}")
        
        # 构建 WHERE 条件
        wheres = []
        params: list = []
        
        # 全文搜索条件（使用 to_tsquery 支持多词查询）
        wheres.append("to_tsvector('simple', COALESCE(primary_name,'')) @@ plainto_tsquery('simple', %s)")
        params.append(request.query)
        
        # 可选过滤条件
        if request.data_source:
            wheres.append("data_source = %s")
            params.append(request.data_source)
        
        if request.list_type:
            wheres.append("list_type = %s")
            params.append(request.list_type)
        
        if request.party_type:
            wheres.append("party_type = %s")
            params.append(request.party_type)
        
        where_clause = " AND ".join(wheres) if wheres else "TRUE"
        
        # 查询总数 - 使用参数化查询
        count_sql = "SELECT COUNT(*) as total FROM ofac_parties WHERE " + where_clause
        
        # 查询结果（带相关性排序）- 使用参数化查询
        query_sql = (
            "SELECT id, party_type, primary_name, data_source, list_type, external_ref, publication_date, "
            "ts_rank(to_tsvector('simple', COALESCE(primary_name,'')), plainto_tsquery('simple', %s)) as rank "
            "FROM ofac_parties WHERE " + where_clause + " ORDER BY rank DESC, publication_date DESC LIMIT %s OFFSET %s"
        )
        
        with self.db.get_cursor() as cur:
            # 获取总数
            cur.execute(count_sql, params)
            total = cur.fetchone()['total']
            
            # 获取结果
            query_params = [request.query] + params + [request.limit, request.offset]
            cur.execute(query_sql, query_params)
            rows = cur.fetchall()
            
            items = [
                PartySearchItem(
                    id=row['id'],
                    party_type=row['party_type'],
                    primary_name=row['primary_name'],
                    data_source=row['data_source'],
                    list_type=row['list_type'],
                    external_ref=row['external_ref'],
                    publication_date=row['publication_date'],
                    rank=float(row['rank']) if row['rank'] else None
                )
                for row in rows
            ]
        
        logger.info(f"搜索完成: 找到 {total} 条结果，返回 {len(items)} 条")
        
        return PartySearchData(
            total=total,
            query=request.query,
            items=items,
            offset=request.offset,
            limit=request.limit
        )
    
    async def get_party_detail(self, party_id: int) -> Dict:
        """
        获取 party 详情（包括关联的地点、证件、关系等）
        
        Args:
            party_id: Party ID
        
        Returns:
            详情字典
        """
        with self.db.get_cursor() as cur:
            # 基本信息
            cur.execute("""
                SELECT 
                    id, party_type, primary_name, secondary_names,
                    data_source, list_type, external_ref,
                    publication_id, publication_date,
                    created_at, updated_at
                FROM ofac_parties
                WHERE id = %s
            """, (party_id,))
            party = cur.fetchone()
            
            if not party:
                return {}
            
            # 关联地点
            cur.execute("""
                SELECT 
                    l.country, l.country_code, l.admin1, l.admin2,
                    l.city, l.postal_code, l.address_line,
                    pl.location_role
                FROM ofac_party_locations pl
                JOIN ofac_locations l ON pl.location_id = l.id
                WHERE pl.party_id = %s
            """, (party_id,))
            locations = cur.fetchall()
            
            # 关联证件
            cur.execute("""
                SELECT 
                    document_type, document_number,
                    issuing_country, doc_country_code,
                    issuing_authority, issue_date, expiration_date
                FROM ofac_party_documents
                WHERE party_id = %s
            """, (party_id,))
            documents = cur.fetchall()
            
            # 关系（作为源方）
            cur.execute("""
                SELECT 
                    pr.relationship_type, pr.details,
                    p.primary_name as target_name,
                    p.party_type as target_type
                FROM ofac_party_relationships pr
                JOIN ofac_parties p ON pr.to_party_id = p.id
                WHERE pr.from_party_id = %s
            """, (party_id,))
            relationships_from = cur.fetchall()
            
            # 关系（作为目标方）
            cur.execute("""
                SELECT 
                    pr.relationship_type, pr.details,
                    p.primary_name as source_name,
                    p.party_type as source_type
                FROM ofac_party_relationships pr
                JOIN ofac_parties p ON pr.from_party_id = p.id
                WHERE pr.to_party_id = %s
            """, (party_id,))
            relationships_to = cur.fetchall()
        
        return {
            'party': dict(party),
            'locations': [dict(loc) for loc in locations],
            'documents': [dict(doc) for doc in documents],
            'relationships': {
                'from': [dict(rel) for rel in relationships_from],
                'to': [dict(rel) for rel in relationships_to]
            }
        }

